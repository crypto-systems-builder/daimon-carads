"""The trend rule, its markets, and its free data feed. The backtest and the bot both import this file."""
from __future__ import annotations

import io
import json
import os
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

# name: (yahoo symbol, asset class, one-way cost, assumed dividend yield, base ccy or None, quote ccy)
MARKETS = {
    "EURUSD": ("EURUSD=X", "fx", 1e-4, 0, "EUR", "USD"),
    "GBPUSD": ("GBPUSD=X", "fx", 1e-4, 0, "GBP", "USD"),
    "USDJPY": ("JPY=X", "fx", 1e-4, 0, "USD", "JPY"),
    "AUDUSD": ("AUDUSD=X", "fx", 1e-4, 0, "AUD", "USD"),
    "USDCAD": ("CAD=X", "fx", 1e-4, 0, "USD", "CAD"),
    "USDCHF": ("CHF=X", "fx", 1e-4, 0, "USD", "CHF"),
    "NZDUSD": ("NZDUSD=X", "fx", 1e-4, 0, "NZD", "USD"),
    "GOLD": ("GC=F", "metal", 2e-4, 0, None, "USD"),
    "SILVER": ("SI=F", "metal", 8e-4, 0, None, "USD"),
    "US500": ("^GSPC", "index", 2e-4, 0.020, None, "USD"),
    "US100": ("^NDX", "index", 2e-4, 0.010, None, "USD"),
    "DE40": ("^GDAXI", "index", 2e-4, 0.0, None, "EUR"),
    "UK100": ("^FTSE", "index", 2e-4, 0.037, None, "GBP"),
    "J225": ("^N225", "index", 2e-4, 0.018, None, "JPY"),
}
RATES = {"USD": "DFF", "EUR": "ECBDFR", "GBP": "IRSTCI01GBM156N", "JPY": "IRSTCI01JPM156N", "AUD": "IRSTCI01AUM156N",
         "CAD": "IRSTCI01CAM156N", "CHF": "IRSTCI01CHM156N", "NZD": "IRSTCI01NZM156N"}
LOOKBACKS = (21, 63, 252)
VOL_TARGET, VOL_SPAN, DIVERSIFICATION, MAX_GROSS = 0.10, 60, 2.5, 5.0
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _get(url: str, agent: str = "Mozilla/5.0") -> bytes:
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": agent})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 ** (attempt + 1))


def fetch_prices(start="2000-01-01") -> pd.DataFrame:
    """Daily closes, one column per market, dated by exchange-local day."""
    out = {}
    p1 = int(pd.Timestamp(start, tz="UTC").timestamp())
    for name, (sym, *_rest) in MARKETS.items():
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?interval=1d&period1={p1}&period2={int(time.time())}"
        r = json.loads(_get(url))["chart"]["result"][0]
        idx = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
        s = pd.Series(r["indicators"]["quote"][0]["close"], index=idx, dtype=float).dropna()
        out[name] = s[~s.index.duplicated(keep="last")]
    return clean(pd.DataFrame(out).sort_index())


def clean(px: pd.DataFrame) -> pd.DataFrame:
    px = px[px.index.dayofweek < 5].copy()
    for name in px:
        if MARKETS[name][1] == "index":
            continue
        s = px[name].dropna()
        r, nxt = s.pct_change(fill_method=None), s.pct_change(fill_method=None).shift(-1)
        bad = (r.abs() > 0.05) & (np.sign(nxt) == -np.sign(r)) & (nxt.abs() > 0.8 * r.abs())
        px.loc[s.index[bad], name] = np.nan
    return px.asfreq("B").ffill(limit=7)


def fetch_rates() -> pd.DataFrame:
    out = {}
    for ccy, sid in RATES.items():
        df = pd.read_csv(io.BytesIO(_get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", "curl/8.5.0")), index_col=0, parse_dates=True)
        out[ccy] = pd.to_numeric(df.iloc[:, 0], errors="coerce").dropna() / 100
    return pd.DataFrame(out).sort_index().ffill()


def raw_signal(px: pd.DataFrame) -> pd.DataFrame:
    return sum(np.sign(px / px.shift(n) - 1) for n in LOOKBACKS) / len(LOOKBACKS)


def size(px: pd.DataFrame) -> pd.DataFrame:
    vol = px.pct_change(fill_method=None).ewm(span=VOL_SPAN, min_periods=VOL_SPAN).std() * np.sqrt(252)
    return VOL_TARGET / vol * DIVERSIFICATION / len(MARKETS)


def cap(w: pd.DataFrame) -> pd.DataFrame:
    gross = w.abs().sum(axis=1)
    return w.mul((MAX_GROSS / gross.where(gross > MAX_GROSS, MAX_GROSS)), axis=0)


def weekly(w: pd.DataFrame) -> pd.DataFrame:
    """Hold each Friday's target until the next Friday."""
    return w.where(pd.Series(w.index.dayofweek == 4, index=w.index), axis=0).ffill()


def targets(px: pd.DataFrame) -> pd.DataFrame:
    """Signed exposure per market as a fraction of equity, decided at each day's close (weekly steps)."""
    return weekly(cap(raw_signal(px) * size(px)))
