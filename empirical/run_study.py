"""Out-of-sample test of the meta-labelling Sharpe theory on SPY, IWM, KBE and SOXX.

Train 2006-2017 (purged CV + isotonic calibration), test 2018-2026.
Writes results/summary.json, results/*.csv and results/*.pdf figures.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import brier_score_loss, roc_auc_score

from data import load_prices
from pipeline import ASSETS, FEATURES, Config, build_dataset, fit_meta

SPLIT = pd.Timestamp("2018-01-01")
OUT = Path(__file__).parent / "results"
RULES = ["trend", "meanrev"]
POLICIES = ["trade all", "t = 0.5", "F1-optimal", "fixed point (1+2p')/4", "kappa-max"]
MIN_PARTICIPATION = 0.05
rng = np.random.default_rng(2026)


# ------------------------------------------------------------------ threshold selection (train only)
def choose_thresholds(c: np.ndarray, y: np.ndarray, x: np.ndarray) -> dict:
    grid = np.unique(c)
    keep = [t for t in grid if (c >= t).mean() >= MIN_PARTICIPATION]
    grid = np.array(keep)

    def f1(t):
        d = c >= t
        tp, fp, fn = (d & (y == 1)).sum(), (d & (y == 0)).sum(), (~d & (y == 1)).sum()
        return 2 * tp / (2 * tp + fp + fn)

    def p_prime(t):
        return y[c >= t].mean()

    def kappa(t):
        d = c >= t
        s = x[d].sum()
        return -np.inf if s <= 0 else s**2 / (len(x) * (x[d] ** 2).sum())

    t_f1 = grid[np.argmax([f1(t) for t in grid])]
    gap = np.array([t - (1 + 2 * p_prime(t)) / 4 for t in grid])
    crossing = np.flatnonzero(gap >= 0)
    t_fp = grid[crossing[0]] if crossing.size else grid[-1]
    t_k = grid[np.argmax([kappa(t) for t in grid])]
    return {"trade all": -np.inf, "t = 0.5": 0.5, "F1-optimal": float(t_f1),
            "fixed point (1+2p')/4": float(t_fp), "kappa-max": float(t_k)}


# ------------------------------------------------------------------ Sharpe ratios
def predicted(x: np.ndarray, y: np.ndarray, d: np.ndarray, n_per_year: float) -> dict:
    """Formula-based Sharpe ratios computed from per-signal outcomes, no time-series information."""
    q = d.mean()
    mu, m2 = (d * x).mean(), (d * x**2).mean()
    out = {"q": q, "n_per_year": n_per_year,
           "exact": np.sqrt(n_per_year) * mu / np.sqrt(m2 - mu**2)}
    mu_t, var_t = x[d].mean(), x[d].var()
    out["plugin"] = np.sqrt(n_per_year * q) * mu_t / np.sqrt(var_t)
    p = y.mean()
    alpha, beta = d[y == 1].mean(), d[y == 0].mean()
    A, B = p * alpha, (1 - p) * beta
    out.update(p=p, alpha=alpha, beta=beta, p_prime=A / (A + B))
    out["binary"] = np.sqrt(n_per_year) * (A - B) / np.sqrt(A + B - (A - B) ** 2)
    out["kappa"] = mu**2 / m2
    return out


def daily_pnl(test: pd.DataFrame, d: np.ndarray, days: pd.DatetimeIndex) -> pd.Series:
    pnl = pd.Series(0.0, index=days)
    booked = pd.Series(test["x"].to_numpy() * d, index=test["t1"]).groupby(level=0).sum()
    pnl = pnl.add(booked.reindex(days, fill_value=0.0), fill_value=0.0)
    return pnl


def sharpe(series: pd.Series, periods: int) -> float:
    return float(series.mean() / series.std(ddof=1) * np.sqrt(periods))


def monthly(pnl: pd.Series) -> pd.Series:
    return pnl.groupby(pnl.index.to_period("M")).sum()


def sharpe_rows(a: np.ndarray, periods: int = 12) -> np.ndarray:
    return a.mean(1) / a.std(1, ddof=1) * np.sqrt(periods)


def block_bootstrap_idx(n: int, block: int, reps: int) -> np.ndarray:
    """Stationary-style moving-block bootstrap indices (reps x n)."""
    n_blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n - block, size=(reps, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)).reshape(reps, -1)[:, :n]
    return idx


def paired_z(y: np.ndarray, d: np.ndarray) -> float:
    """Corollary 8.3: z-statistic for Delta = phi_ML - phi_0 from the confusion matrix (binary payoffs)."""
    L = len(y)
    A, B, W = (d & (y == 1)).mean(), (d & (y == 0)).mean(), (~d & (y == 1)).mean()
    q, eta, p = A + B, A - B, A + W
    k = (q - eta**2) ** -1.5
    gA, gB = k * (q - eta / 2), -k * (q + eta / 2)
    h0 = 1 / (4 * (p * (1 - p)) ** 1.5)
    g = np.array([gA - h0, gB, -h0])
    cvec = np.array([A, B, W])
    V = g @ (np.diag(cvec) - np.outer(cvec, cvec)) @ g
    delta = eta / np.sqrt(q - eta**2) - (2 * p - 1) / (2 * np.sqrt(p * (1 - p)))
    return float(delta / np.sqrt(V / L)), float(delta)


def deflated_sharpe(best_daily: pd.Series, trial_srs: np.ndarray) -> float:
    """Bailey & Lopez de Prado (2014) DSR with per-day Sharpe ratios."""
    sr = best_daily.mean() / best_daily.std(ddof=1)
    T = len(best_daily)
    g3, g4 = stats.skew(best_daily), stats.kurtosis(best_daily, fisher=False)
    N = len(trial_srs)
    emc = 0.5772156649
    sr0 = np.std(trial_srs, ddof=1) * ((1 - emc) * stats.norm.ppf(1 - 1 / N)
                                      + emc * stats.norm.ppf(1 - 1 / (N * np.e)))
    z = (sr - sr0) * np.sqrt(T - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr**2)
    return float(stats.norm.cdf(z))


# ------------------------------------------------------------------ main
def run():
    cfg = Config()
    px = load_prices()
    OUT.mkdir(exist_ok=True)
    summary, rows, asset_rows, reliab, daily_store = {}, [], [], [], {}

    for rule in RULES:
        data = build_dataset(px, rule, cfg)
        train = data[(data.index < SPLIT) & (data["t1"] < SPLIT)]
        test = data[data.index >= SPLIT]
        model, cal, c_tr = fit_meta(train, cfg)
        c_te = cal.predict(model.predict_proba(test[FEATURES].to_numpy())[:, 1])
        raw_te = model.predict_proba(test[FEATURES].to_numpy())[:, 1]
        thr = choose_thresholds(c_tr, train["y"].to_numpy(), train["x"].to_numpy())

        y, x = test["y"].to_numpy(), test["x"].to_numpy()
        days = pd.bdate_range(test.index.min(), test["t1"].max())
        years = len(days) / 252
        n_year = len(test) / years

        summary[rule] = {
            "n_train": int(len(train)), "n_test": int(len(test)),
            "test_start": str(test.index.min().date()), "test_end": str(test["t1"].max().date()),
            "auc_test": float(roc_auc_score(y, raw_te)),
            "brier_test": float(brier_score_loss(y, c_te)),
            "brier_base": float(brier_score_loss(y, np.full_like(c_te, train["y"].mean()))),
            "avg_uniqueness": float(data["uniq"].mean()),
            "share_vertical": float((data["barrier"] == "vertical").mean()),
            "mean_abs_x": float(np.abs(data["x"]).mean()),
            "thresholds": thr,
        }

        # Reliability on quantile bins: calibrated probabilities cluster near 1/2.
        ranks = pd.Series(c_te).rank(method="first")
        which = pd.qcut(ranks, 6, labels=False).to_numpy()
        for b in np.unique(which):
            m = which == b
            reliab.append({"rule": rule, "pred": c_te[m].mean(), "obs": y[m].mean(), "n": int(m.sum())})

        days_tr = pd.bdate_range(train.index.min(), train["t1"].max())
        n_year_tr = len(train) / (len(days_tr) / 252)
        y_tr, x_tr = train["y"].to_numpy(), train["x"].to_numpy()
        rets = px[ASSETS].pct_change().loc[SPLIT:]
        summary[rule]["mean_pairwise_corr_test"] = float(
            rets.corr().to_numpy()[np.triu_indices(len(ASSETS), 1)].mean())

        pnl_all_m = monthly(daily_pnl(test, np.ones(len(test), bool), days))
        boot_idx = block_bootstrap_idx(len(pnl_all_m), 6, 5000)
        boot_all = sharpe_rows(pnl_all_m.to_numpy()[boot_idx])
        for pol in POLICIES:
            d = c_te >= thr[pol]
            pred = predicted(x, y, d, n_year)
            pnl = daily_pnl(test, d, days)
            daily_store[(rule, pol)] = pnl
            pm = monthly(pnl)
            boot_sr = sharpe_rows(pm.to_numpy()[boot_idx])
            boot_diff = boot_sr - boot_all
            # Design effect estimated on the training years with the same threshold (OOF probabilities).
            d_tr = c_tr >= thr[pol]
            pred_tr = predicted(x_tr, y_tr, d_tr, n_year_tr)
            real_tr = sharpe(monthly(daily_pnl(train, d_tr, days_tr)), 12)
            de_train = (pred_tr["exact"] / real_tr) ** 2 if np.sign(pred_tr["exact"]) == np.sign(real_tr) else np.nan
            z, delta = paired_z(y, d) if pol != "trade all" else (np.nan, 0.0)
            realised_m = sharpe(pm, 12)
            rows.append({
                "rule": rule, "policy": pol, "threshold": thr[pol], **pred,
                "realised_monthly": realised_m, "realised_daily": sharpe(pnl, 252),
                "ci_lo": float(np.percentile(boot_sr, 2.5)), "ci_hi": float(np.percentile(boot_sr, 97.5)),
                "diff_vs_all": realised_m - sharpe(pnl_all_m, 12),
                "diff_ci_lo": float(np.percentile(boot_diff, 2.5)),
                "diff_ci_hi": float(np.percentile(boot_diff, 97.5)),
                "paired_z": z, "delta_phi": delta,
                "de_test": (pred["exact"] / realised_m) ** 2, "de_train": de_train,
                "corrected": pred["exact"] / np.sqrt(de_train) if np.isfinite(de_train) else np.nan,
            })
            if pol in ("trade all", "t = 0.5", "fixed point (1+2p')/4"):
                for tk in ASSETS:
                    m = (test["asset"] == tk).to_numpy()
                    pr = predicted(x[m], y[m], d[m], m.sum() / years)
                    asset_rows.append({"rule": rule, "policy": pol, "asset": tk,
                                       "n_test": int(m.sum()), "q": pr["q"], "p": pr["p"],
                                       "pred_binary": pr["binary"], "pred_exact": pr["exact"],
                                       "pred_plugin": pr["plugin"],
                                       "realised_monthly": sharpe(monthly(daily_pnl(test[m], d[m], days)), 12)})

    res = pd.DataFrame(rows)
    trial_srs = np.array([s.mean() / s.std(ddof=1) for s in daily_store.values()])
    best = res[res["policy"] != "trade all"].sort_values("realised_monthly").iloc[-1]
    summary["dsr_best"] = {"rule": best["rule"], "policy": best["policy"],
                           "realised_monthly": float(best["realised_monthly"]),
                           "n_trials": int(len(trial_srs)),
                           "dsr": deflated_sharpe(daily_store[(best["rule"], best["policy"])], trial_srs)}
    summary["fixed_point_minus_half"] = fixed_point_vs_half(daily_store)
    make_figures(res, pd.DataFrame(asset_rows), pd.DataFrame(reliab), daily_store)
    res.to_csv(OUT / "policies.csv", index=False)
    pd.DataFrame(asset_rows).to_csv(OUT / "assets.csv", index=False)
    pd.DataFrame(reliab).to_csv(OUT / "reliability.csv", index=False)
    pd.DataFrame({f"{r}|{p}": s for (r, p), s in daily_store.items()}).to_csv(OUT / "daily_pnl.csv")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=float))

    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(json.dumps(summary, indent=2, default=float))
    print(res[["rule", "policy", "threshold", "q", "p", "alpha", "beta", "p_prime", "kappa", "binary",
               "exact", "plugin", "realised_monthly", "realised_daily", "ci_lo", "ci_hi",
               "diff_vs_all", "diff_ci_lo", "diff_ci_hi", "paired_z", "de_train", "de_test",
               "corrected"]].round(3).to_string())
    print(pd.DataFrame(asset_rows).round(3).to_string())


def fixed_point_vs_half(daily_store) -> dict:
    """Paired block bootstrap of the monthly Sharpe difference: fixed-point threshold minus t = 0.5."""
    boot_rng = np.random.default_rng(1)
    out = {}
    for rule in RULES:
        a = monthly(daily_store[(rule, "fixed point (1+2p')/4")]).to_numpy()
        b = monthly(daily_store[(rule, "t = 0.5")]).to_numpy()
        n, blk, reps = len(a), 6, 5000
        starts = boot_rng.integers(0, n - blk, size=(reps, int(np.ceil(n / blk))))
        idx = (starts[:, :, None] + np.arange(blk)).reshape(reps, -1)[:, :n]
        diff = sharpe_rows(a[idx]) - sharpe_rows(b[idx])
        out[rule] = {"diff": float(sharpe_rows(a[None])[0] - sharpe_rows(b[None])[0]),
                     "ci": [float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))]}
    return out


def make_figures(res, assets, reliab, daily_store):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 9, "font.family": "serif"})
    colors = {"trend": "#1f5fa8", "meanrev": "#b8442f"}

    # 1. predicted vs realised Sharpe (pooled and per asset)
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    for rule, g in assets.groupby("rule"):
        ax.scatter(g["pred_exact"], g["realised_monthly"], s=18, color=colors[rule], alpha=0.75,
                   label=f"{rule}, single ETF")
    for rule, g in res[res["policy"].isin(["trade all", "t = 0.5", "fixed point (1+2p')/4"])].groupby("rule"):
        ax.scatter(g["exact"], g["realised_monthly"], s=55, marker="D", facecolor="none",
                   edgecolor=colors[rule], label=f"{rule}, pooled")
    lim = [-1.0, 1.4]
    ax.plot(lim, lim, "k--", lw=0.8)
    ax.set_xlim(lim), ax.set_ylim(lim)
    ax.set_xlabel("Predicted Sharpe ratio, Theorem 3.2 (independent bets)")
    ax.set_ylabel("Realised Sharpe ratio (monthly, annualised)")
    ax.legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "pred_vs_realised.pdf")
    plt.close(fig)

    # 2. reliability of the calibrated meta-probability on the test set
    fig, ax = plt.subplots(figsize=(3.6, 3.3))
    for rule, g in reliab.groupby("rule"):
        ax.plot(g["pred"], g["obs"], "o-", ms=3.5, color=colors[rule], label=rule)
    ax.plot([0.35, 0.65], [0.35, 0.65], "k--", lw=0.8)
    ax.set_xlabel("Calibrated meta-probability (test)")
    ax.set_ylabel("Observed win rate (test)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "reliability.pdf")
    plt.close(fig)

    # 3. cumulative out-of-sample PnL
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8), sharey=True)
    styles = {"trade all": ("0.5", "-"), "t = 0.5": ("#2a9d8f", "-"),
              "fixed point (1+2p')/4": ("k", "-")}
    for ax, rule in zip(axes, ["trend", "meanrev"]):
        for pol, (col, ls) in styles.items():
            s = daily_store[(rule, pol)].cumsum()
            ax.plot(s.index, s.to_numpy(), color=col, ls=ls, lw=1.1, label=pol)
        ax.set_title(f"{rule} primary rule", fontsize=9)
        ax.axhline(0, color="k", lw=0.5)
        ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(2))
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    axes[0].set_ylabel("Cumulative PnL (risk units)")
    axes[1].legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "cumulative_pnl.pdf")
    plt.close(fig)


if __name__ == "__main__":
    run()
