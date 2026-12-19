"""Primary signals, triple-barrier labels, features, purged CV and the meta model.

Follows Advances in Financial Machine Learning (Lopez de Prado, 2018):
CUSUM event sampling (Ch. 2), triple-barrier labels and meta-labelling (Ch. 3),
average-uniqueness sample weights (Ch. 4), purged k-fold with embargo (Ch. 7).
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.isotonic import IsotonicRegression

ASSETS = ["SPY", "IWM", "KBE", "SOXX"]
# Round-trip cost in return units (spread plus slippage), larger for thinner ETFs.
COSTS = {"SPY": 0.0002, "IWM": 0.0003, "KBE": 0.0008, "SOXX": 0.0005}


@dataclass(frozen=True)
class Config:
    vol_span: int = 50          # EWM span for daily volatility
    cusum_k: float = 2.0        # CUSUM threshold in daily-vol units
    barrier_k: float = 2.0      # profit-take / stop-loss width in daily-vol units
    horizon: int = 10           # vertical barrier in trading days
    warmup: int = 260           # days needed before features are defined
    embargo_days: int = 10
    n_folds: int = 5
    seed: int = 7


def cusum_events(r: pd.Series, h: pd.Series) -> pd.DatetimeIndex:
    """Symmetric CUSUM filter with a time-varying threshold h."""
    out, sp, sn = [], 0.0, 0.0
    for t, x in r.items():
        ht = h.get(t, np.nan)
        if not np.isfinite(ht):
            continue
        sp, sn = max(0.0, sp + x), min(0.0, sn + x)
        if sp > ht:
            sp = 0.0
            out.append(t)
        elif sn < -ht:
            sn = 0.0
            out.append(t)
    return pd.DatetimeIndex(out)


def primary_side(close: pd.Series, rule: str) -> pd.Series:
    """Side chosen by the primary model: +1 long, -1 short."""
    ma20 = close.rolling(20).mean()
    if rule == "trend":
        return np.sign(ma20 - close.rolling(50).mean())
    if rule == "meanrev":
        return -np.sign(close - ma20)
    raise ValueError(rule)


def triple_barrier(close: pd.Series, events: pd.DatetimeIndex, side: pd.Series,
                   sigma: pd.Series, cfg: Config, cost: float) -> pd.DataFrame:
    """Enter at the close after the event day; exit at the first barrier touched (close-to-close)."""
    idx = close.index
    pos = idx.get_indexer(events)
    rows = []
    for t, p in zip(events, pos):
        s = side.loc[t]
        if s == 0 or not np.isfinite(s) or p + 1 >= len(idx):
            continue
        entry_i = p + 1
        b = cfg.barrier_k * sigma.loc[t]
        last_i = min(entry_i + cfg.horizon, len(idx) - 1)
        if last_i - entry_i < cfg.horizon:      # incomplete label at the end of the sample
            continue
        path = s * (close.iloc[entry_i + 1:last_i + 1].to_numpy() / close.iloc[entry_i] - 1.0)
        up, dn = np.flatnonzero(path >= b), np.flatnonzero(path <= -b)
        first_up = up[0] if up.size else np.inf
        first_dn = dn[0] if dn.size else np.inf
        if first_up < first_dn:
            k, barrier = int(first_up), "pt"
        elif first_dn < first_up:
            k, barrier = int(first_dn), "sl"
        else:
            k, barrier = len(path) - 1, "vertical"
        ret = path[k] - cost
        rows.append({"t0": t, "entry": idx[entry_i], "t1": idx[entry_i + 1 + k],
                     "side": s, "b": b, "ret": ret, "x": ret / b, "barrier": barrier})
    df = pd.DataFrame(rows).set_index("t0")
    df["y"] = (df["x"] > 0).astype(int)
    return df


def make_features(close: pd.Series, side: pd.Series, sigma: pd.Series,
                  vix: pd.Series, spy: pd.Series) -> pd.DataFrame:
    """Features known at the event close; momentum-type features are signed by the side."""
    r = np.log(close).diff()
    f = pd.DataFrame(index=close.index)
    f["log_vol"] = np.log(sigma)
    f["vol_regime"] = sigma / sigma.rolling(250).median()
    for k in (1, 5, 20, 60):
        f[f"mom_{k}"] = side * r.rolling(k).sum() / (sigma * np.sqrt(k))
    ma20, ma50 = close.rolling(20).mean(), close.rolling(50).mean()
    f["ma_spread"] = side * (ma20 - ma50) / (close * sigma)
    f["z20"] = side * (close - ma20) / close.rolling(20).std()
    f["dist_high"] = side * (close / close.rolling(252).max() - 1.0) / sigma
    f["dist_low"] = side * (close / close.rolling(252).min() - 1.0) / sigma
    f["vix"] = vix.reindex(close.index).ffill()
    f["vix_chg5"] = np.log(f["vix"]).diff(5)
    spy_r = np.log(spy.reindex(close.index).ffill()).diff()
    f["mkt_mom20"] = side * spy_r.rolling(20).sum() / (spy_r.rolling(50).std() * np.sqrt(20))
    f["side"] = side
    return f


def build_dataset(px: pd.DataFrame, rule: str, cfg: Config) -> pd.DataFrame:
    frames = []
    for tk in ASSETS:
        close = px[tk].dropna()
        r = np.log(close).diff()
        sigma = r.ewm(span=cfg.vol_span).std()
        events = cusum_events(r.dropna(), cfg.cusum_k * sigma)
        events = events[events >= close.index[cfg.warmup]]
        side = primary_side(close, rule)
        lab = triple_barrier(close, events, side, sigma, cfg, COSTS[tk])
        feats = make_features(close, side, sigma, px["VIX"], px["SPY"]).loc[lab.index]
        d = lab.join(feats.drop(columns="side"))
        d["asset"] = tk
        frames.append(d)
    data = pd.concat(frames).dropna().sort_index()
    for tk in ASSETS:
        data[f"is_{tk}"] = (data["asset"] == tk).astype(int)
    data["uniq"] = average_uniqueness(data)
    return data


FEATURES = ["log_vol", "vol_regime", "mom_1", "mom_5", "mom_20", "mom_60", "ma_spread",
            "z20", "dist_high", "dist_low", "vix", "vix_chg5", "mkt_mom20", "side"] + \
           [f"is_{tk}" for tk in ASSETS]


def average_uniqueness(data: pd.DataFrame) -> pd.Series:
    """Average uniqueness of each label over its life, concurrency counted within each asset."""
    u = pd.Series(np.nan, index=range(len(data)))
    reset = data.reset_index()
    for tk, g in reset.groupby("asset"):
        days = pd.DatetimeIndex(sorted(set(g["entry"]).union(g["t1"])))
        span = pd.date_range(days.min(), days.max(), freq="B")
        conc = pd.Series(0, index=span)
        for e, t1 in zip(g["entry"], g["t1"]):
            conc.loc[e:t1] += 1
        for i, e, t1 in zip(g.index, g["entry"], g["t1"]):
            u.loc[i] = (1.0 / conc.loc[e:t1]).mean()
    return pd.Series(u.to_numpy(), index=data.index)


def purged_kfold(data: pd.DataFrame, n_folds: int, embargo_days: int):
    """Contiguous folds in time; drop training labels that overlap the test span plus an embargo."""
    t0 = data.index.to_numpy()
    t1 = data["t1"].to_numpy()
    order = np.arange(len(data))
    for test_idx in np.array_split(order, n_folds):
        lo, hi = t0[test_idx].min(), t1[test_idx].max()
        hi_emb = hi + np.timedelta64(embargo_days, "D") * 1.4   # trading days to calendar days
        overlap = (t0 <= hi_emb) & (t1 >= lo)
        train_idx = order[~overlap]
        yield train_idx, test_idx


def make_model(cfg: Config, avg_u: float) -> RandomForestClassifier:
    return RandomForestClassifier(n_estimators=500, min_samples_leaf=40, max_features="sqrt",
                                  max_samples=float(np.clip(avg_u, 0.1, 1.0)), bootstrap=True,
                                  n_jobs=-1, random_state=cfg.seed)


def oof_probabilities(train: pd.DataFrame, cfg: Config) -> np.ndarray:
    oof = np.full(len(train), np.nan)
    X, y, w = train[FEATURES].to_numpy(), train["y"].to_numpy(), train["uniq"].to_numpy()
    for tr, te in purged_kfold(train, cfg.n_folds, cfg.embargo_days):
        m = make_model(cfg, w[tr].mean()).fit(X[tr], y[tr], sample_weight=w[tr])
        oof[te] = m.predict_proba(X[te])[:, 1]
    return oof


def fit_meta(train: pd.DataFrame, cfg: Config):
    """Return (model, calibrator, calibrated out-of-fold probabilities on the training set)."""
    raw_oof = oof_probabilities(train, cfg)
    cal = IsotonicRegression(out_of_bounds="clip", y_min=0.0, y_max=1.0)
    cal.fit(raw_oof, train["y"].to_numpy())
    model = make_model(cfg, train["uniq"].mean()).fit(
        train[FEATURES].to_numpy(), train["y"].to_numpy(), sample_weight=train["uniq"].to_numpy())
    return model, cal, cal.predict(raw_oof)
