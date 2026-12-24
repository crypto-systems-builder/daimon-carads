"""Bot tests against a fake broker over real HTTP. No network, no account.   python3 test_bot.py"""
import json, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import numpy as np, pandas as pd
os.environ.update(CAPITAL_API_KEY="k", CAPITAL_IDENTIFIER="u", CAPITAL_API_PASSWORD="p")
import bot, strategy as st
bot.CONFIG["confirm_wait_s"] = 0
PX = dict(EURUSD=1.07, GBPUSD=1.28, USDJPY=162, AUDUSD=.65, USDCAD=1.43, USDCHF=.86, NZDUSD=.54, GOLD=3660, SILVER=42, US500=7378, US100=27865, DE40=26305, UK100=10946, J225=60600)
S = {}
def reset(**k): S.clear(); S.update(pos={}, orders=[], equity=10000.0, hedge=False, reject=None, closed=None, **k)
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, d, code=200, h=()):
        self.send_response(code); [self.send_header(*x) for x in h]; self.end_headers(); self.wfile.write(json.dumps(d).encode())
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path.endswith("/session"): return self.out({}, h=[("CST", "c"), ("X-SECURITY-TOKEN", "x")])
        assert self.headers["CST"] == "c"
        S["orders"].append(b)
        if b["epic"] != S["reject"]: S["pos"][b["epic"]] = S["pos"].get(b["epic"], 0) + b["size"] * (1 if b["direction"] == "BUY" else -1)
        self.out({"dealReference": "o_" + b["epic"]})
    def do_GET(self):
        p = self.path.removeprefix("/api/v1")
        if p == "/accounts": return self.out({"accounts": [{"preferred": True, "currency": "EUR", "balance": {"balance": S["equity"]}}]})
        if p == "/accounts/preferences": return self.out({"hedgingMode": S["hedge"]})
        if p == "/positions": return self.out({"positions": [{"position": {"size": abs(q), "direction": "BUY" if q > 0 else "SELL"}, "market": {"epic": m}} for m, q in S["pos"].items() if abs(q) > 1e-9]})
        if p.startswith("/confirms/"): return self.out({"dealStatus": "REJECTED" if p.endswith(str(S["reject"])) else "ACCEPTED", "level": 1})
        m = p.split("/")[-1]; fx = st.MARKETS[m][1] == "fx"
        self.out({"instrument": {"currency": st.MARKETS[m][5], "lotSize": 1}, "dealingRules": {"minDealSize": {"value": 100 if fx else .01}, "minSizeIncrement": {"value": 100 if fx else .01}},
                  "snapshot": {"bid": PX[m], "offer": PX[m], "marketStatus": "CLOSED" if m == S["closed"] else "TRADEABLE"}})
srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
api = lambda: bot.Capital(f"http://127.0.0.1:{srv.server_port}")
px, W = pd.Series(PX), pd.Series({m: (.15 if i % 2 else -.15) for i, m in enumerate(st.MARKETS)})
def usd(m): return S["pos"].get(m, 0) * PX[m] * bot.usd_per(st.MARKETS[m][5], px)

reset(); assert bot.rebalance(api(), W, px) == []                       # opens all, right side, USD size within one lot step
for m in W.index:
    step = (100 if st.MARKETS[m][1] == "fx" else .01) * PX[m] * bot.usd_per(st.MARKETS[m][5], px)
    assert 0 <= abs(W[m]) * 10000 * 1.07 - abs(usd(m)) < step + 1e-6 and usd(m) * W[m] > 0, (m, usd(m))
n = len(S["orders"]); assert n == 14
bot.rebalance(api(), W, px); assert len(S["orders"]) == n               # second run: nothing to do
bot.rebalance(api(), -W, px); assert all(usd(m) * W[m] < 0 for m in W.index)       # flips side
S["equity"] = 7900; bot.rebalance(api(), W, px); assert all(abs(q) < 1e-6 for q in S["pos"].values())   # -21%: halts and closes
reset(); S["equity"] = 50000; bot.rebalance(api(), W, px); assert abs(usd("EURUSD")) < 1700             # sizing capped at start_equity
reset(); S["reject"] = "GOLD"; assert bot.rebalance(api(), W, px) == ["GOLD"] and len(S["pos"]) == 13   # rejection reported, rest continue
reset(); S["closed"] = "US500"; assert bot.rebalance(api(), W, px) == [] and "US500" not in S["pos"]
reset(); S["hedge"] = True
try: bot.rebalance(api(), W, px); raise SystemExit("hedging mode not refused")
except RuntimeError: assert not S["orders"]
i = pd.bdate_range("2024-01-01", "2026-12-24"); r = np.random.default_rng(1).normal(0, .01, (len(i), 14))
P = pd.DataFrame(100 * np.exp(r.cumsum(0)), i, list(st.MARKETS)); t = pd.Timestamp("2026-12-24"); a, d = bot.latest_targets(P, t)
Q = P.copy(); Q.loc[t] *= 3; assert np.allclose(a, bot.latest_targets(Q, t)[0]) and d < t                # ignores today's unfinished bar
Q.iloc[:, 0] = np.nan
try: bot.latest_targets(Q, t); raise SystemExit("missing data not refused")
except RuntimeError: pass
assert bot.HOST.startswith("https://demo-")
print("PASS: sizing, no-churn, flip, loss halt, size cap, rejection, closed market, hedging refusal, unfinished bar, missing data")
