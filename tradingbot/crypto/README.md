# BloFin demo paper bot — "liquidity sweep" rule

Paper trades BTC-USDT and ETH-USDT perpetuals on **BloFin's demo account** (fake funds, real prices).
The rule comes from an Instagram reel and is pre-registered, with results, in `docs/lab-notebook.md`
(2026-12-13).

**Status: the rule showed no edge in the backtest** (2017-2022, 36 settings, none beat random entries).
The bot runs the reel's plain reading as a forward test that is *expected to fail*. Demo funds only.

## Files
- `sweep.py` — the rule (`signals()`), backtest, random-entry baseline, self-tests.
- `blofin_bot.py` — stateless bot; imports the same `signals()`. Refuses any host but BloFin demo.
- `bot_config.json` — which setting runs, risk per trade (1%), notional cap (3x equity).
- `.github/workflows/blofin-paper-bot.yml` — runs it after every 4h candle close.

## Set up (once)
1. BloFin → switch to **Demo Trading** → create an API key there: **Trade** permission, **no Transfer**,
   set a passphrase.
2. GitHub → this repo → Settings → Secrets and variables → Actions → add `BLOFIN_API_KEY`,
   `BLOFIN_API_SECRET`, `BLOFIN_PASSPHRASE`.
3. The schedule only runs from the default branch. Until keys exist the workflow dry-runs.

## Check on it
- GitHub → Actions → "BloFin demo paper bot" → latest run log (decision per symbol, orders, equity).
- Locally: `python3 blofin_bot.py run --dry-run` (no keys needed), `python3 blofin_bot.py status`.
- Expect about 1-2 trades a month per symbol; most runs log "signal on it: False".

## Reproduce the research
`python3 sweep.py fetch && python3 sweep.py selftest && python3 sweep.py sweep`

## Kill review (pre-registered)
At 30 trades or 3 months: stop if cumulative R is below the 5th percentile of the backtest's
distribution for that many trades. Never move this to real funds without a passed out-of-sample test.
