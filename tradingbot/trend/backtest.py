"""Backtest of the pre-registered trend rule (docs/lab-notebook.md, 2026-12-24).
    python3 backtest.py selftest | python3 backtest.py run"""
import json
import os
import sys

import numpy as np
import pandas as pd

import strategy as st

START, END = "2007-06-01", "2026-12-23"
MARKUP = {"fx": 0.01, "metal": 0.04, "index": 0.04}
LAG = 2   # decide at close t, fill at close t+1, so the first return earned is t+2


def load():
    os.makedirs(st.DATA, exist_ok=True)
    f, g = os.path.join(st.DATA, "px.pkl"), os.path.join(st.DATA, "rates.pkl")
    if not (os.path.exists(f) and os.path.exists(g)):
        st.fetch_prices().to_pickle(f); st.fetch_rates().to_pickle(g)
    px = pd.read_pickle(f).loc[:END]
    return px, pd.read_pickle(g).reindex(px.index, method="ffill").bfill()


def carry(px, rates):
    """Annual return of being long besides price moves, before the broker's markup."""
    c = {}
    for m, (_, kind, _, div, base, quote) in st.MARKETS.items():
        c[m] = (rates[base] - rates[quote]) if kind == "fx" else div - rates[quote]
    return pd.DataFrame(c)


def pnl(w, px, rates, spread_mult=1.0, markup=None, extra=0.0, parts=False):
    markup = markup or MARKUP
    mk = pd.Series({m: markup[v[1]] + extra for m, v in st.MARKETS.items()})
    sp = pd.Series({m: v[2] * spread_mult for m, v in st.MARKETS.items()})
    held = w.shift(LAG).fillna(0.0)
    gross = (held * px.pct_change(fill_method=None).fillna(0)).sum(axis=1)
    fin = (held * carry(px, rates) / 252).sum(axis=1)
    fee = (held.abs() * mk / 252).sum(axis=1)
    # a trade filled at close t+1 is held from t+2, so its spread is charged the day it starts to count
    spread = (held.diff().abs() * sp).sum(axis=1)
    net = (gross + fin - fee - spread).loc[START:END]
    return (net, *(x.loc[START:END] for x in (gross, fin, fee, spread))) if parts else net


def stats(r):
    eq = (1 + r).cumprod()
    return dict(sharpe=round(r.mean() / r.std() * 252 ** .5, 3), cagr=round(eq.iloc[-1] ** (252 / len(r)) - 1, 4), vol=round(r.std() * 252 ** .5, 4),
                maxdd=round((eq / eq.cummax().clip(lower=1) - 1).min(), 3), t=round(r.mean() / r.std() * len(r) ** .5, 2))


def shifted(px, rates, n=1000, seed=7):
    """Random time-shift of each market's signal: same persistence, no information. Vectorised in numpy."""
    rng = np.random.default_rng(seed)
    sig, sz = st.raw_signal(px).loc["2006-06-01":], st.size(px).loc["2006-06-01":]
    idx = sig.index
    S, Z = sig.fillna(0).values, sz.fillna(0).values
    fri = idx.dayofweek.values == 4
    hold = np.maximum.accumulate(np.where(fri, np.arange(len(idx)), 0))
    R = (px.pct_change(fill_method=None).fillna(0) + carry(px, rates) / 252).reindex(idx).values
    mk = np.array([MARKUP[v[1]] for v in st.MARKETS.values()]) / 252
    sp = np.array([v[2] for v in st.MARKETS.values()])
    keep = (idx >= START) & (idx <= END)
    out = []
    for _ in range(n):
        off = rng.integers(252, len(idx) - 252, S.shape[1])
        X = np.column_stack([np.roll(S[:, j], off[j]) for j in range(S.shape[1])]) * Z
        g = np.abs(X).sum(1, keepdims=True); X = X * (st.MAX_GROSS / np.maximum(g, st.MAX_GROSS))
        H = np.zeros_like(X); H[LAG:] = X[hold][:-LAG]
        r = (H * R - np.abs(H) * mk).sum(1) - (np.abs(np.diff(H, axis=0, prepend=0)) * sp).sum(1)
        r = r[keep]; out.append(r.mean() / r.std() * 252 ** .5)
    return np.array(out)


def selftest():
    px, rates = load()
    full = st.targets(px)
    for cut in ("2009-03-04", "2015-01-15", "2020-03-18", "2025-07-02"):       # no lookahead
        a, b = st.targets(px.loc[:cut]).iloc[-1], full.loc[:cut].iloc[-1]
        assert np.allclose(a, b), cut
    w = pd.DataFrame(0.0, px.index, px.columns); w.loc["2024-01-05":, "GOLD"] = 1.0   # hand-checked single long
    r = pnl(w, px, rates).loc["2024-01-01":"2024-01-12"]
    first = r[r != 0].index[0]
    assert first == pd.Timestamp("2024-01-09"), first                          # Fri decide, Mon fill, Tue first return
    hand = px.GOLD["2024-01-09"] / px.GOLD["2024-01-08"] - 1 - rates.USD["2024-01-09"] / 252 - 0.04 / 252 - 2e-4
    assert abs(r[first] - hand) < 1e-12
    oracle = np.sign(px.pct_change(fill_method=None).shift(-LAG)) * st.size(px)  # engine must reward real foresight
    assert stats(pnl(oracle, px, rates))["sharpe"] > 5
    print("selftest: PASS (no lookahead, hand-checked costs/timing, oracle)")


def run():
    px, rates = load(); w = st.targets(px)
    net, gross, fin, fee, spread = pnl(w, px, rates, parts=True)
    base = shifted(px, rates)
    longw = st.weekly(st.cap(st.size(px)))
    res = dict(net=stats(net), h1_2007_2014=stats(net[:"2014"]), h2_2015_2026=stats(net["2015":]),
               stress=stats(pnl(w, px, rates, 2.0, extra=0.01)), futures_like_diagnostic=stats(pnl(w, px, rates, markup=dict.fromkeys(MARKUP, 0.003))),
               always_long=stats(pnl(longw, px, rates)), shifted_p50=round(float(np.median(base)), 3), shifted_p95=round(float(np.quantile(base, .95)), 3),
               annual_parts=dict(price=round(gross.mean() * 252, 4), carry=round(fin.mean() * 252, 4), broker_markup=round(-fee.mean() * 252, 4), spread=round(-spread.mean() * 252, 4)),
               avg_gross_exposure=round(w.abs().sum(axis=1).loc[START:].mean(), 2),
               by_class={k: stats(pnl(w.mul(pd.Series({m: float(v[1] == k) for m, v in st.MARKETS.items()})), px, rates))["sharpe"] for k in MARKUP},
               by_year={str(y): round((1 + g).prod() - 1, 3) for y, g in net.groupby(net.index.year)})
    s, a, b, x = res["net"]["sharpe"], res["h1_2007_2014"]["sharpe"], res["h2_2015_2026"]["sharpe"], res["stress"]["sharpe"]
    ok = s >= .4 and a > 0 and b > 0 and x >= .2 and s > res["shifted_p95"]
    res["verdict"] = ("STRONG" if ok and res["net"]["t"] >= 2 and s > res["always_long"]["sharpe"] else "PASS" if ok else "KILL" if s < .2 else "WEAK")
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"selftest": selftest, "run": run}[sys.argv[1]]()
