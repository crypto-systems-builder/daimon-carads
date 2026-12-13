"""Liquidity-sweep rule: signals, backtest and random-entry baseline.

The exact rule is pre-registered in docs/lab-notebook.md (2026-12-13). The
signal function here is the single source of truth: the backtest and the live
Blofin bot both call `signals()`.

    python3 sweep.py fetch [--end 2022-12-31]   # Binance spot 4h klines -> $CRYPTODATA
    python3 sweep.py sweep                      # in-sample grid + baseline -> results/
    python3 sweep.py selftest                   # causality + accounting checks

Conventions: bars are indexed by open time (UTC). A signal is decided at the
CLOSE of bar i using bars <= i only and is filled at the OPEN of bar i+1.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

DATA = os.environ.get("CRYPTODATA", "/home/user/cryptodata")
HERE = os.path.dirname(os.path.abspath(__file__))
SYMBOLS = ["BTCUSDT", "ETHUSDT"]
IS_END = "2022-12-31"
FEE, SLIP, FUNDING_8H = 0.0006, 0.0002, 0.0001      # per side, per side, per 8h on notional
BAR_HOURS = 4
GRID = [dict(n=n, a=a, m=m, side=s) for n in (2, 3, 5) for a in (2, 3, 4) for m in (1, 3) for s in ("long", "both")]
REEL_DEFAULT = dict(n=3, a=3, m=3, side="long")


# ------------------------------------------------------------------ data
def fetch_binance(symbol: str, start: str, end: str) -> pd.DataFrame:
    """4h klines from Binance's public market-data mirror, [start, end] inclusive (UTC dates)."""
    t = int(pd.Timestamp(start, tz="UTC").timestamp() * 1000)
    t_end = int((pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)).timestamp() * 1000) - 1
    rows = []
    while t < t_end:
        url = (f"https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval=4h"
               f"&startTime={t}&endTime={t_end}&limit=1000")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "sweep-research/1.0"}), timeout=40) as r:
            batch = json.load(r)
        if not batch:
            break
        rows += batch
        t = batch[-1][0] + 1
        time.sleep(0.25)
    df = pd.DataFrame([r[:6] for r in rows], columns=["t", "o", "h", "l", "c", "v"]).astype(float)
    df["t"] = pd.to_datetime(df["t"], unit="ms", utc=True)
    return df.drop_duplicates("t").set_index("t").sort_index()


def load(symbol: str, split: str = "is") -> pd.DataFrame:
    return pd.read_parquet(os.path.join(DATA, split, f"{symbol}_4h.parquet"))


# ------------------------------------------------------------------ signals
def atr(h, l, c, n=14):
    pc = np.roll(c, 1)
    pc[0] = c[0]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    out = np.full(len(c), np.nan)
    if len(c) >= n:
        cs = np.cumsum(tr)
        out[n - 1:] = (cs[n - 1:] - np.concatenate(([0.0], cs[:-n]))) / n
    return out


def _long_signals(h, l, c, n, a, m):
    """Long-side state machine. Returns [(i, stop, target)] with i = signal bar."""
    N = len(c)
    A = atr(h, l, c)
    out = []
    last_pl = None                    # (index, price) of the latest confirmed pivot low
    state = 0                         # 0 idle, 1 waiting for corrective low, 2 waiting for sweep/re-entry
    L0 = H1 = L1 = 0.0
    iH = 0
    sweep_start = -1
    sweep_low = 0.0
    for i in range(2 * n, N):
        p = i - n                     # candidate pivot bar, confirmed by bar i
        is_pl = l[p] == l[p - n:i + 1].min()
        is_ph = h[p] == h[p - n:i + 1].max()
        # ---- invalidation / progress of an armed setup, using bar i only
        if state:
            if c[i] < L0 or h[i] > H1:
                state = 0
        if state == 2:
            if sweep_start < 0 and l[i] < L1:
                sweep_start, sweep_low = i, l[i]
            if sweep_start >= 0:
                sweep_low = min(sweep_low, l[i])
                if i - sweep_start >= m:
                    state = 0                         # window lapsed
                elif c[i] > L1 and not math.isnan(A[i]):
                    out.append((i, sweep_low - 0.1 * A[i], H1))
                    state = 0
        elif state == 1 and is_pl and p > iH and L0 < l[p] < H1:
            L1, state, sweep_start = l[p], 2, -1
            # bars after the pivot cannot have traded below it (else it is no pivot)
        # ---- arm a new setup from a freshly confirmed pivot high
        if state == 0 and is_ph and last_pl is not None and last_pl[0] < p and not math.isnan(A[p]):
            l0, hi = last_pl[1], h[p]
            if hi - l0 >= a * A[p] and c[last_pl[0]:i + 1].min() >= l0:
                L0, H1, iH, state = l0, hi, p, 1
        if is_pl:
            last_pl = (p, l[p])
    return out


def signals(df: pd.DataFrame, n: int, a: float, m: int, side: str = "long") -> list[dict]:
    """Entry signals on closed bars. Each: {i, dir, stop, target}; fill at open of bar i+1."""
    h, l, c = (df[k].to_numpy(float) for k in "hlc")
    ev = [dict(i=i, dir=1, stop=s, target=t) for i, s, t in _long_signals(h, l, c, n, a, m)]
    if side == "both":                # exact mirror: run the long logic on the negated series
        ev += [dict(i=i, dir=-1, stop=-s, target=-t) for i, s, t in _long_signals(-l, -h, -c, n, a, m)]
    return sorted(ev, key=lambda e: e["i"])


# ------------------------------------------------------------------ backtest
def _exit(o, h, l, start, d, stop, target):
    """Walk forward from bar `start` (the entry bar). Returns (exit_bar, price, reason)."""
    for j in range(start, len(o)):
        if d > 0:
            if j > start and o[j] <= stop:
                return j, o[j], "stop"                # gapped through the stop
            if l[j] <= stop:
                return j, stop, "stop"                # stop first if both in one bar
            if j > start and o[j] >= target:
                return j, o[j], "tp"
            if h[j] >= target:
                return j, target, "tp"
        else:
            if j > start and o[j] >= stop:
                return j, o[j], "stop"
            if h[j] >= stop:
                return j, stop, "stop"
            if j > start and o[j] <= target:
                return j, o[j], "tp"
            if l[j] <= target:
                return j, target, "tp"
    return len(o) - 1, None, "open"


def trade_R(d, entry, exit_px, stop, bars, fee=FEE, slip=SLIP, funding=FUNDING_8H):
    """Net result in R (multiples of the risk entry->stop), after fees, slippage, funding."""
    e = entry * (1 + d * slip)
    x = exit_px * (1 - d * slip)
    risk = abs(e - stop)
    gross = d * (x - e)
    costs = fee * (e + x) + d * funding * e * bars * BAR_HOURS / 8.0     # longs pay funding, shorts receive
    return (gross - costs) / risk


def backtest(df: pd.DataFrame, params: dict, fee=FEE, slip=SLIP) -> pd.DataFrame:
    o, h, l = (df[k].to_numpy(float) for k in "ohl")
    rows, busy_until = [], -1
    for e in signals(df, params["n"], params["a"], params["m"], params["side"]):
        k = e["i"] + 1
        if k >= len(o) or k <= busy_until:
            continue                                  # no next bar yet / already in a position
        d, entry, stop, target = e["dir"], o[k], e["stop"], e["target"]
        if d * (entry - stop) <= 0 or d * (target - entry) <= 0:
            continue                                  # opened beyond the stop or the target
        rr = abs(target - entry) / abs(entry - stop)
        if rr < 1.0:
            continue
        j, px, why = _exit(o, h, l, k, d, stop, target)
        if why == "open":
            continue                                  # still open at the end of the data
        busy_until = j
        rows.append(dict(t_in=df.index[k], t_out=df.index[j], dir=d, entry=entry, stop=stop, target=target,
                         exit=px, reason=why, bars=j - k + 1, rr=rr, stop_frac=abs(entry - stop) / entry,
                         R=trade_R(d, entry, px, stop, j - k + 1, fee, slip)))
    return pd.DataFrame(rows)


def random_baseline(df: pd.DataFrame, trades: pd.DataFrame, runs: int, rng) -> np.ndarray:
    """Mean R of `runs` sets of random entries: same count, direction mix, stop distance and
    reward:risk (drawn jointly from the strategy's own trades), random entry bars."""
    o, h, l = (df[k].to_numpy(float) for k in "ohl")
    n_tr = len(trades)
    geo = trades[["dir", "stop_frac", "rr"]].to_numpy(float)
    means = np.empty(runs)
    for r in range(runs):
        ks = rng.integers(20, len(o) - 2, n_tr)
        g = geo[rng.integers(0, n_tr, n_tr)]
        Rs = []
        for k, (d, sf, rr) in zip(ks, g):
            entry = o[k]
            stop = entry * (1 - d * sf)
            target = entry * (1 + d * sf * rr)
            j, px, why = _exit(o, h, l, k, d, stop, target)
            if why == "open":
                px = o[j]
            Rs.append(trade_R(d, entry, px, stop, j - k + 1))
        means[r] = np.mean(Rs)
    return means


def stats(R: pd.Series) -> dict:
    n = len(R)
    if n == 0:
        return dict(trades=0, mean_R=0.0, t=0.0, win_rate=0.0, pf=0.0, total_R=0.0, max_dd_R=0.0)
    sd = R.std(ddof=1) if n > 1 else 0.0
    eq = R.cumsum()
    loss = -R[R < 0].sum()
    return dict(trades=n, mean_R=float(R.mean()), t=float(R.mean() / sd * math.sqrt(n)) if sd > 0 else 0.0,
                win_rate=float((R > 0).mean()), pf=float(R[R > 0].sum() / loss) if loss > 0 else float("inf"),
                total_R=float(R.sum()), max_dd_R=float((eq - np.maximum(eq.cummax(), 0)).min()))


def cid(p):
    return f"n{p['n']}_a{p['a']}_m{p['m']}_{p['side']}"


def evaluate(params: dict, split: str, runs: int, seed: int = 11) -> dict:
    rng = np.random.default_rng(seed)
    per, base_runs, all_R, all_stress = {}, [], [], []
    for s in SYMBOLS:
        df = load(s, split)
        tr = backtest(df, params)
        st = backtest(df, params, fee=2 * FEE, slip=2 * SLIP)
        per[s] = stats(tr["R"]) if len(tr) else stats(pd.Series(dtype=float))
        if len(tr):
            all_R.append(tr.assign(symbol=s))
            base_runs.append(random_baseline(df, tr, runs, rng) * len(tr))   # run totals, weighted by count
        if len(st):
            all_stress.append(st["R"])
    T = pd.concat(all_R).sort_values("t_in") if all_R else pd.DataFrame(columns=["R"])
    out = dict(config_id=cid(params), params=params, split=split, **stats(T["R"]), per_symbol=per)
    out["stress_mean_R"] = float(pd.concat(all_stress).mean()) if all_stress else 0.0
    if len(T):
        base = np.sum(base_runs, axis=0) / len(T)
        out.update(base_median=float(np.median(base)), base_p10=float(np.percentile(base, 10)),
                   base_p90=float(np.percentile(base, 90)), base_p95=float(np.percentile(base, 95)),
                   pct_vs_base=float((base < out["mean_R"]).mean()),
                   stop_rate=float((T["reason"] == "stop").mean()), avg_rr=float(T["rr"].mean()),
                   avg_bars=float(T["bars"].mean()), long_share=float((T["dir"] > 0).mean()))
    return out


def neighbours(p):
    axes = dict(n=(2, 3, 5), a=(2, 3, 4), m=(1, 3))
    for k, vals in axes.items():
        i = vals.index(p[k])
        for j in (i - 1, i + 1):
            if 0 <= j < len(vals):
                yield cid({**p, k: vals[j]})


def run_sweep(runs=1000):
    res_dir = os.path.join(HERE, "results")
    os.makedirs(res_dir, exist_ok=True)
    rows = [evaluate(p, "is", runs) for p in GRID]
    by = {r["config_id"]: r for r in rows}
    for r in rows:
        nb = [by[c]["mean_R"] for c in neighbours(r["params"])]
        r["neighbour_median_R"] = float(np.median(nb))
        r["passes"] = dict(
            trades=r["trades"] >= 60,
            both_symbols=all(v["mean_R"] > 0 and v["trades"] > 0 for v in r["per_symbol"].values()),
            beats_random_p95=r.get("base_p95") is not None and r["mean_R"] > r["base_p95"],
            stress=r["stress_mean_R"] > 0,
            neighbours=r["mean_R"] > 0 and r["neighbour_median_R"] >= 0.5 * r["mean_R"])
        r["qualifies"] = all(r["passes"].values())
    with open(os.path.join(res_dir, "is_trials.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps(r, default=float) + "\n")
    q = sorted([r for r in rows if r["qualifies"]], key=lambda r: -r["mean_R"])
    summary = dict(n_trials=len(rows), median_mean_R=float(np.median([r["mean_R"] for r in rows])),
                   share_positive=float(np.mean([r["mean_R"] > 0 for r in rows])),
                   share_beating_random_p95=float(np.mean([r["passes"]["beats_random_p95"] for r in rows])),
                   candidate=q[0]["config_id"] if q else None,
                   reel_default=by[cid(REEL_DEFAULT)])
    json.dump(summary, open(os.path.join(res_dir, "is_summary.json"), "w"), indent=1, default=float)
    print(f"{'config':18s} {'N':>4s} {'meanR':>7s} {'t':>6s} {'win':>5s} {'PF':>5s} {'rand p50':>8s} {'p95':>6s} {'pct':>5s} {'stress':>7s} {'nbr':>6s} ok")
    for r in sorted(rows, key=lambda r: -r["mean_R"]):
        print(f"{r['config_id']:18s} {r['trades']:4d} {r['mean_R']:+7.3f} {r['t']:+6.2f} {r['win_rate']:5.0%} {r['pf']:5.2f} "
              f"{r.get('base_median', float('nan')):+8.3f} {r.get('base_p95', float('nan')):+6.3f} {r.get('pct_vs_base', float('nan')):5.0%} "
              f"{r['stress_mean_R']:+7.3f} {r['neighbour_median_R']:+6.3f} {'YES' if r['qualifies'] else ''}")
    print(json.dumps({k: v for k, v in summary.items() if k != "reel_default"}, indent=1))


def selftest():
    df = load("BTCUSDT")
    ok = True
    # 1. causality: signals at bars < T must not change when all later bars are removed
    for p in (REEL_DEFAULT, dict(n=5, a=2, m=1, side="both")):
        full = signals(df, p["n"], p["a"], p["m"], p["side"])
        for T in (3000, 6000, 9000):
            cut = signals(df.iloc[:T], p["n"], p["a"], p["m"], p["side"])
            want = [e for e in full if e["i"] < T]
            same = cut == want
            ok &= same
            print(f"{'PASS' if same else 'FAIL'} causality {cid(p)} T={T}: {len(cut)} signals vs {len(want)}")
    # 2. accounting by hand: long 100 -> target 110, stop 95, held 6 bars
    R = trade_R(1, 100.0, 110.0, 95.0, 6)
    e, x = 100 * 1.0002, 110 * 0.9998
    hand = ((x - e) - 0.0006 * (e + x) - 0.0001 * e * 3) / (e - 95)
    good = abs(R - hand) < 1e-12 and 1.9 < R < 2.0
    ok &= good
    print(f"{'PASS' if good else 'FAIL'} accounting: R={R:.4f} hand={hand:.4f} (gross 2.00R before costs)")
    # 3. a stopped trade loses slightly more than 1R; short mirror symmetric apart from funding
    Rl, Rs = trade_R(1, 100.0, 95.0, 95.0, 1), trade_R(-1, 100.0, 105.0, 105.0, 1)
    good = -1.06 < Rl < -1.0 and -1.06 < Rs < -1.0
    ok &= good
    print(f"{'PASS' if good else 'FAIL'} stop-out: long {Rl:.4f}, short {Rs:.4f}")
    # 4. every backtest trade obeys the rule's geometry and fills after its signal
    tr = backtest(df, dict(n=3, a=3, m=3, side="both"))
    good = bool(((tr["dir"] * (tr["entry"] - tr["stop"]) > 0) & (tr["rr"] >= 1) & (tr["t_out"] >= tr["t_in"])).all()
                and tr["t_in"].is_monotonic_increasing and (tr["t_in"].iloc[1:].values > tr["t_out"].iloc[:-1].values).all())
    ok &= good
    print(f"{'PASS' if good else 'FAIL'} trade geometry + one position at a time ({len(tr)} trades)")
    # 5. random baseline of a zero-edge market is ~ -costs: shuffle check on the strategy's own geometry
    base = random_baseline(df, tr, 200, np.random.default_rng(1))
    print(f"INFO random-entry baseline (both sides) mean R: median {np.median(base):+.3f}, p10 {np.percentile(base, 10):+.3f}, p90 {np.percentile(base, 90):+.3f}")
    print("ALL SELFTESTS PASSED" if ok else "SELFTEST FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "sweep", "selftest"])
    ap.add_argument("--start", default="2017-08-17")
    ap.add_argument("--end", default=IS_END)
    ap.add_argument("--split", default="is")
    ap.add_argument("--runs", type=int, default=1000)
    a = ap.parse_args()
    if a.cmd == "fetch":
        os.makedirs(os.path.join(DATA, a.split), exist_ok=True)
        for s in SYMBOLS:
            d = fetch_binance(s, a.start, a.end)
            d.to_parquet(os.path.join(DATA, a.split, f"{s}_4h.parquet"))
            print(s, len(d), d.index.min(), d.index.max())
    elif a.cmd == "sweep":
        run_sweep(a.runs)
    else:
        selftest()
