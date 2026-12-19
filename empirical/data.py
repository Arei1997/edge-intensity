"""Download and cache daily adjusted closes for the study universe."""
from pathlib import Path

import pandas as pd

TICKERS = {
    "SPY": "S&P 500",
    "IWM": "Russell 2000",
    "KBE": "S&P Banks",
    "SOXX": "Semiconductors",
}
MARKET_TICKERS = ["^VIX"]
START, END = "2005-01-01", "2026-12-19"
CACHE = Path(__file__).parent / "data" / "prices.csv"


def load_prices(refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        return pd.read_csv(CACHE, index_col=0, parse_dates=True)
    import yfinance as yf

    raw = yf.download(list(TICKERS) + MARKET_TICKERS, start=START, end=END,
                      auto_adjust=True, progress=False)["Close"]
    raw = raw.rename(columns={"^VIX": "VIX"}).dropna(how="all")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(CACHE)
    return raw


if __name__ == "__main__":
    px = load_prices(refresh=True)
    print(px.shape)
    print(px.apply(lambda s: (s.first_valid_index().date(), s.last_valid_index().date(), s.isna().sum())))
    print(px.tail(3))
