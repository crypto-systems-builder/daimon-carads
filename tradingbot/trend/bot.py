"""FX + metals + indices trend bot for a Capital.com DEMO account. Runs once per call (GitHub Actions, weekdays).

    python3 bot.py paper     # no keys: today's targets + simulated result since the start date
    python3 bot.py run       # demo account: move positions to the targets
    python3 bot.py status    # demo account: equity and positions
    python3 bot.py flatten   # demo account: close this bot's markets

Env: CAPITAL_API_KEY, CAPITAL_IDENTIFIER (login email), CAPITAL_API_PASSWORD (the API key's own password).
The host is hard-coded to the demo API. Use a demo account with nothing else on it: the bot owns all 14 markets.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
import urllib.error
import urllib.request

import pandas as pd

import strategy as st

HOST = "https://demo-api-capital.backend-capital.com"
CONFIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")))


def log(msg):
    print(time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime()), msg, flush=True)


def latest_targets(px: pd.DataFrame, today: pd.Timestamp) -> tuple[pd.Series, pd.Timestamp]:
    """Targets from completed days only. Refuses stale or missing data."""
    px = px.loc[px.index < today]
    w = st.targets(px).iloc[-1]
    if w.isna().any():
        raise RuntimeError(f"no target for {list(w[w.isna()].index)}: data missing, holding")
    return w, px.index[-1]


def load_live():
    today = pd.Timestamp.now(tz="UTC").tz_localize(None).normalize()
    raw = st.fetch_prices(str((today - pd.Timedelta(days=900)).date()))
    done = raw.loc[raw.index < today]
    if (today - done.index[-1]).days > 5:
        raise RuntimeError(f"price feed stale (last day {done.index[-1].date()}), holding")
    flat = done.tail(8).nunique() == 1          # clean() forward-fills, so a dead feed shows up as a flat line
    if flat.any():
        raise RuntimeError(f"price feed frozen for {list(flat[flat].index)}, holding")
    return raw, today


class Capital:
    def __init__(self, host=HOST):
        self.host, self.tok = host, {}
        key, user, pw = (os.environ.get(k, "") for k in ("CAPITAL_API_KEY", "CAPITAL_IDENTIFIER", "CAPITAL_API_PASSWORD"))
        if not (key and user and pw):
            sys.exit("missing CAPITAL_API_KEY / CAPITAL_IDENTIFIER / CAPITAL_API_PASSWORD")
        self.call("POST", "/session", {"identifier": user, "password": pw}, {"X-CAP-API-KEY": key})

    def call(self, method, path, body=None, headers=None):
        time.sleep(0.15)                          # limit is 10 requests/s
        req = urllib.request.Request(self.host + "/api/v1" + path, method=method, data=json.dumps(body).encode() if body else None,
                                     headers={"Content-Type": "application/json", **self.tok, **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                if r.headers.get("CST"):
                    self.tok = {"CST": r.headers["CST"], "X-SECURITY-TOKEN": r.headers["X-SECURITY-TOKEN"]}
                return json.load(r)
        except urllib.error.HTTPError as e:      # never retried: a repeated order could double a position
            raise RuntimeError(f"{method} {path}: HTTP {e.code} {e.read()[:200]!r}")

    def account(self):
        a = next(x for x in self.call("GET", "/accounts")["accounts"] if x["preferred"])
        return float(a["balance"]["balance"]), a["currency"]

    def positions(self) -> dict:
        out = {}
        for p in self.call("GET", "/positions")["positions"]:
            q = float(p["position"]["size"]) * (1 if p["position"]["direction"] == "BUY" else -1)
            out[p["market"]["epic"]] = out.get(p["market"]["epic"], 0.0) + q
        return out

    def order(self, epic, qty):
        ref = self.call("POST", "/positions", {"epic": epic, "direction": "BUY" if qty > 0 else "SELL", "size": abs(qty)})["dealReference"]
        time.sleep(CONFIG["confirm_wait_s"])
        c = self.call("GET", f"/confirms/{ref}")
        if c.get("dealStatus") != "ACCEPTED":
            raise RuntimeError(f"{epic}: order rejected {c.get('rejectReason') or c.get('dealStatus')}")
        return c.get("level")


def usd_per(ccy: str, px: pd.Series) -> float:
    if ccy == "USD":
        return 1.0
    if ccy + "USD" in px:
        return float(px[ccy + "USD"])
    return 1.0 / float(px["USD" + ccy])


def plan_order(weight, equity, acct_ccy, held, mkt, px) -> float:
    """Signed deal size that moves `held` to the target, or 0 when the change is too small to be worth the spread."""
    rules, inst, snap = mkt["dealingRules"], mkt["instrument"], mkt["snapshot"]
    mid = (snap["bid"] + snap["offer"]) / 2
    unit = mid * float(inst.get("lotSize") or 1) * usd_per(inst["currency"], px)      # USD value of size 1
    target = weight * equity * usd_per(acct_ccy, px) / unit
    step, least = float(rules["minSizeIncrement"]["value"]), float(rules["minDealSize"]["value"])
    qty = math.copysign(math.floor(abs(target - held) / step + 1e-9) * step, target - held)
    if abs(qty) < least or (held * target > 0 and abs(target - held) < CONFIG["rebalance_band"] * abs(target)):
        return 0.0
    return round(qty, 8)


def rebalance(api, weights: pd.Series, px: pd.Series):
    equity, ccy = api.account()
    if api.call("GET", "/accounts/preferences").get("hedgingMode"):
        raise RuntimeError("hedging mode is ON: opposite orders would stack instead of net. Turn it off in Capital.com settings")
    floor = CONFIG["start_equity"] * (1 - CONFIG["max_loss"])
    halted = equity < floor
    if halted:
        log(f"HALT: equity {equity:.2f} {ccy} is below {floor:.2f}; closing everything")
        weights = weights * 0.0
    held, failed = api.positions(), []
    sized = min(equity, CONFIG["start_equity"])   # never size up beyond the configured amount
    log(f"equity {equity:.2f} {ccy}, sizing on {sized:.2f}")
    for m in weights.index:
        try:
            mkt = api.call("GET", f"/markets/{m}")
            have = held.get(m, 0.0)
            qty = -have if halted or weights[m] == 0 else plan_order(weights[m], sized, ccy, have, mkt, px)
            if not qty:
                log(f"{m}: target {weights[m]:+.1%}, holding {have:g}, no trade"); continue
            if mkt["snapshot"]["marketStatus"] != "TRADEABLE":
                log(f"{m}: market closed, will retry next run"); continue
            level = api.order(m, qty)
            log(f"{m}: target {weights[m]:+.1%}, {'BUY' if qty > 0 else 'SELL'} {abs(qty):g} @ {level}")
            now = api.positions().get(m, 0.0)
            if abs(now - (have + qty)) > 1e-6:
                raise RuntimeError(f"position is {now:g}, expected {have + qty:g}")
        except Exception as e:                    # one market failing must not stop the rest
            failed.append(m); log(f"{m}: ERROR {e}")
    return failed


def paper():
    import backtest as bt
    raw, today = load_live()
    w, asof = latest_targets(raw, today)
    log(f"verdict {CONFIG['verdict']} | targets from data to {asof.date()} (share of equity, minus = short)")
    for m, x in w.items():
        log(f"  {m:7s} {x:+7.1%}")
    log(f"  gross {w.abs().sum():.0%}, net {w.sum():+.0%}")
    px = raw.loc[raw.index < today]
    rates = st.fetch_rates().reindex(px.index, method="ffill").bfill()
    bt.START, bt.END = CONFIG["paper_start"], str(asof.date())
    net = bt.pnl(st.targets(px).where(px.index.to_series() >= CONFIG["paper_start"], 0.0), px, rates)
    if len(net):
        log(f"simulated since {CONFIG['paper_start']}: {(1 + net).prod() - 1:+.2%} over {len(net)} trading days")
    else:
        log(f"simulated track record starts {CONFIG['paper_start']}; no completed day yet")


def main(cmd):
    if cmd == "paper":
        return paper()
    api = Capital()
    if cmd == "status":
        eq, ccy = api.account(); log(f"demo equity {eq:.2f} {ccy}")
        for m, q in api.positions().items():
            log(f"  {m} {q:+g}")
        return
    if cmd == "flatten":
        px, w = None, pd.Series(0.0, index=list(st.MARKETS))
    else:
        raw, today = load_live()
        w, asof = latest_targets(raw, today)
        px = raw.loc[asof]
        log(f"verdict {CONFIG['verdict']} | data to {asof.date()}")
    failed = rebalance(api, w, px)
    sys.exit(f"failed: {failed}" if failed else 0)


if __name__ == "__main__":
    cmds = ("paper", "run", "status", "flatten")
    if len(sys.argv) != 2 or sys.argv[1] not in cmds:
        sys.exit(f"usage: bot.py {'|'.join(cmds)}")
    main(sys.argv[1])
