# Trend bot: FX, gold/silver, stock indices (Capital.com demo)

**Status: demo money only. The rule FAILED its backtest** (2007-2026: net Sharpe -0.19, about -2% a year). It runs to
prove the machine works end to end and to collect real broker costs, not because it is expected to make money.

| File | What it does |
|---|---|
| `strategy.py` | The rule, the 14 markets, the free price feed. Used by both the backtest and the bot |
| `backtest.py` | `selftest`, `run`. Results in `results.json` |
| `crosscheck.py` | Same rule on Federal Reserve FX rates, to rule out bad Yahoo data |
| `bot.py` | `paper` (no keys), `run`, `status`, `flatten` |
| `test_bot.py` | Tests against a fake broker |
| `config.json` | Start equity, 20% loss halt, verdict label |

## Set up (once)
1. Open a Capital.com **demo** account with nothing else on it. Set its balance to 10,000 (or change `start_equity`;
   a balance more than 20% below it triggers the halt). Hedging mode off.
2. Turn on 2FA, then Settings > API integrations > Generate key. Choose a separate password for the key.
3. GitHub > this repo > Settings > Secrets and variables > Actions: add `CAPITAL_API_KEY`, `CAPITAL_IDENTIFIER`
   (login email), `CAPITAL_API_PASSWORD`.
4. The schedule (weekdays 14:23 UTC) only runs from the default branch. Without keys it does the paper run.

This repo is public, so **its Actions logs are public too**: they show demo equity and positions, never credentials.

## Safety
Demo host is hard-coded. Closes everything at -20%. Never sizes above `start_equity`. Holds on missing, stale or
frozen prices. Never retries an order. Checks the position after every order and fails the run on a mismatch.

Not yet tested against the real demo API: instrument names, lot sizes and netting are taken from the API docs.

## Rule for real money
None, until a rule passes a pre-registered test in `docs/lab-notebook.md` and then a demo review.
