"""Paper-trading bot for BloFin DEMO futures. Runs once per invocation (cron).

    python3 blofin_bot.py run [--dry-run]     # check the latest closed 4h bar, trade if it signals
    python3 blofin_bot.py status              # balance, open positions, recent closed positions

Demo only: the bot refuses to talk to any host other than BloFin's demo API.
Keys come from the environment (BLOFIN_API_KEY, BLOFIN_API_SECRET,
BLOFIN_PASSPHRASE) - never from a file in the repo. --dry-run needs no keys.

It is stateless: every run rebuilds the setup from candle history with the
same `signals()` the backtest uses, and asks the exchange what is open. Each
entry is a market order with stop-loss and take-profit attached, sized so a
stop-out loses RISK_PCT of equity.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

import pandas as pd

from sweep import signals

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO_BASE = "https://demo-trading-openapi.blofin.com"
CONFIG = json.load(open(os.path.join(HERE, "bot_config.json")))
BAR_MS = 4 * 3600 * 1000
HISTORY_BARS = 1400              # enough for the setup state to match a full-history run
FRESH_MS = 90 * 60 * 1000        # act only on a bar that closed within the last 90 minutes


def log(msg):
    print(time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime()), msg, flush=True)


def request(method: str, path: str, body=None, auth: bool = False):
    base = os.environ.get("BLOFIN_BASE", DEMO_BASE)
    if base != DEMO_BASE:
        sys.exit("refusing to run: this bot is demo-only (BLOFIN_BASE must be the demo host)")
    data = json.dumps(body) if body is not None else ""
    headers = {"Content-Type": "application/json", "User-Agent": "daimon-sweep-bot/1.0"}
    if auth:
        key, secret, phrase = (os.environ.get(k, "") for k in ("BLOFIN_API_KEY", "BLOFIN_API_SECRET", "BLOFIN_PASSPHRASE"))
        if not (key and secret and phrase):
            sys.exit("missing BLOFIN_API_KEY / BLOFIN_API_SECRET / BLOFIN_PASSPHRASE")
        ts, nonce = str(int(time.time() * 1000)), str(uuid.uuid4())
        digest = hmac.new(secret.encode(), f"{path}{method}{ts}{nonce}{data}".encode(), hashlib.sha256).hexdigest()
        headers.update({"ACCESS-KEY": key, "ACCESS-SIGN": base64.b64encode(digest.encode()).decode(),
                        "ACCESS-TIMESTAMP": ts, "ACCESS-NONCE": nonce, "ACCESS-PASSPHRASE": phrase})
    req = urllib.request.Request(base + path, data=data.encode() if data else None, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path.split('?')[0]}: HTTP {e.code} {e.read()[:300]!r}")
    if str(out.get("code")) != "0":
        raise RuntimeError(f"{method} {path.split('?')[0]}: {out.get('code')} {out.get('msg')} {str(out.get('data'))[:300]}")
    return out["data"]


def closed_candles(inst: str) -> pd.DataFrame:
    rows, after = [], None
    while len(rows) < HISTORY_BARS:
        q = f"/api/v1/market/candles?instId={inst}&bar=4H&limit=1440" + (f"&after={after}" if after else "")
        batch = request("GET", q)
        if not batch:
            break
        rows += batch
        after = min(int(r[0]) for r in batch)
        if len(batch) < 1440:
            break
    df = pd.DataFrame([[int(r[0])] + [float(x) for x in r[1:5]] + [r[8]] for r in rows], columns=["ts", "o", "h", "l", "c", "confirm"])
    df = df[df["confirm"] == "1"].drop_duplicates("ts").sort_values("ts").tail(HISTORY_BARS)
    df.index = pd.to_datetime(df["ts"], unit="ms", utc=True)
    return df


def round_tick(px: float, tick: float) -> str:
    dec = max(0, -int(math.floor(math.log10(tick) + 1e-9)))
    return f"{round(round(px / tick) * tick, dec):.{dec}f}"


def plan(inst: str) -> dict | None:
    """The order the rule wants right now for `inst`, or None."""
    p = CONFIG["params"]
    df = closed_candles(inst)
    last_ts = int(df["ts"].iloc[-1])
    age = time.time() * 1000 - (last_ts + BAR_MS)
    ev = [e for e in signals(df, p["n"], p["a"], p["m"], p["side"]) if e["i"] == len(df) - 1]
    log(f"{inst}: {len(df)} closed bars, last closed {df.index[-1]:%Y-%m-%d %H:%M} ({age / 60000:.0f} min ago), signal on it: {bool(ev)}")
    if not ev:
        return None
    if not 0 <= age <= FRESH_MS:
        log(f"{inst}: signal bar is stale, skipping")
        return None
    e = ev[0]
    px = float(request("GET", f"/api/v1/market/tickers?instId={inst}")[0]["last"])
    d, stop, target = e["dir"], e["stop"], e["target"]
    if d * (px - stop) <= 0 or d * (target - px) <= 0:
        log(f"{inst}: price {px} already beyond stop {stop:.2f} or target {target:.2f}, skipping")
        return None
    rr = abs(target - px) / abs(px - stop)
    if rr < 1.0:
        log(f"{inst}: reward:risk {rr:.2f} < 1, skipping")
        return None
    return dict(inst=inst, dir=d, px=px, stop=stop, target=target, rr=rr, bar_ts=last_ts)


def execute(o: dict, dry: bool):
    inst = o["inst"]
    spec = request("GET", f"/api/v1/market/instruments?instId={inst}")[0]
    cval, lot, min_size, tick = (float(spec[k]) for k in ("contractValue", "lotSize", "minSize", "tickSize"))
    if dry:
        equity = float(CONFIG.get("dry_run_equity", 10000))
    else:
        if any(float(x.get("positions", 0)) != 0 for x in request("GET", f"/api/v1/account/positions?instId={inst}", auth=True)):
            log(f"{inst}: already in a position, skipping")
            return
        equity = float(request("GET", "/api/v1/account/balance", auth=True)["totalEquity"])
    risk_cash = equity * CONFIG["risk_pct"] / 100.0
    contracts = risk_cash / (abs(o["px"] - o["stop"]) * cval)
    contracts = min(contracts, CONFIG["max_leverage"] * equity / (o["px"] * cval))     # cap notional
    contracts = math.floor(contracts / lot + 1e-9) * lot
    if contracts < min_size:
        log(f"{inst}: size {contracts} below minimum {min_size}, skipping")
        return
    lot_dec = max(0, -int(math.floor(math.log10(lot) + 1e-9)))
    side = "buy" if o["dir"] > 0 else "sell"
    body = {"instId": inst, "marginMode": "cross", "positionSide": "net", "side": side, "orderType": "market",
            "size": f"{contracts:.{lot_dec}f}", "clientOrderId": f"sw{inst.replace('-', '')}{o['bar_ts'] // 1000}",
            "tpTriggerPrice": round_tick(o["target"], tick), "tpOrderPrice": "-1",
            "slTriggerPrice": round_tick(o["stop"], tick), "slOrderPrice": "-1"}
    log(f"{inst}: {side.upper()} {body['size']} contracts @ ~{o['px']} | stop {body['slTriggerPrice']} | target {body['tpTriggerPrice']} "
        f"| R:R {o['rr']:.2f} | risk ${risk_cash:.2f} of ${equity:.2f}")
    if dry:
        log("dry-run: order not sent")
        return
    res = request("POST", "/api/v1/trade/order", body, auth=True)
    log(f"{inst}: order result {res}")


def run(dry: bool):
    log(f"config {CONFIG['config_id']} ({CONFIG['label']}), risk {CONFIG['risk_pct']}%/trade, {'DRY-RUN' if dry else 'DEMO account'}")
    failed = False
    for inst in CONFIG["instruments"]:
        try:
            o = plan(inst)
            if o:
                execute(o, dry)
        except Exception as e:           # one instrument failing must not stop the other
            failed = True
            log(f"{inst}: ERROR {e}")
    sys.exit(1 if failed else 0)


def status():
    bal = request("GET", "/api/v1/account/balance", auth=True)
    log(f"demo equity: {float(bal['totalEquity']):.2f} USDT")
    pos = [p for p in request("GET", "/api/v1/account/positions", auth=True) if float(p.get("positions", 0)) != 0]
    for p in pos:
        log(f"open: {p['instId']} {p['positions']} contracts @ {float(p['averagePrice']):.2f}, unrealized {float(p['unrealizedPnl']):+.2f}")
    if not pos:
        log("open positions: none")
    hist = request("GET", "/api/v1/account/positions-history?limit=20", auth=True)
    for h in hist:
        log(f"closed: {h.get('instId')} pnl {h.get('realizedPnl')} opened {h.get('createTime')} closed {h.get('updateTime')}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "status"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run(a.dry_run) if a.cmd == "run" else status()
