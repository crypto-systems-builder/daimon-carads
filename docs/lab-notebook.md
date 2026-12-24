# Lab Notebook

Append-only log of non-trivial passes through the loop in `CLAUDE.md`. Newest at
the bottom. Read before starting related work. Failures belong here — they are the map.

## Entry template

```
### <date> — <short title>
CONSTRAINT   what limited output here, measured (Law 2)
HYPOTHESIS   If X, then Y — because Z
PREDICTION   written before the test
RESULT       what happened, including what didn't fit
CONCLUSION   kept / killed / revised
PROCEDURE    Do X, under condition C, to get Y — because Z
NEXT         the next question, and where the constraint moved
```

## Entries

### 2026-11-24 — Forex bot: does any rule-based FX strategy beat retail costs out-of-sample?

**Status: PRE-REGISTERED (written before any strategy was run). Results are appended below; nothing above the RESULT line is edited after the fact.**

```
CONSTRAINT   Execution plumbing exists (tradingbot/liquidcharts-bridge.js). The binding
             constraint for "a profitable bot" is evidence of an edge that survives retail
             costs out-of-sample. First sub-constraint was data: Dukascopy reset our
             connections after 4 files (throttle) -> switched to FXCM's public candles:
             hourly bid+ask, 2012-01..2026-11, 28 pairs, retail-realistic spreads.
             Known gap: no 2008 crisis in the sample.
QUESTION     Does any pre-registered strategy family reach OOS (2020-01..2026-11) net
             Sharpe >= 0.4 after FXCM bid/ask + 0.2 pip slippage/side + policy-rate swaps
             with 1%/yr broker markup?
```

**Setup (fixed before results).** Engine `tradingbot/research/fxlab.py`: signal at bar close, fill at a later bar's open at actual bid/ask; every trade has a stop; size = 1% equity risked to the stop (mirrors the live bridge: `volume: {equityPercent}` + `sl`). Basket = all 28 pairs, equal weight. In-sample (IS) = 2012-2019. OOS = 2020-01-01 onward, **encrypted** until candidates are frozen and committed.

**Hypotheses, predictions and grids (trial counts fixed now):**

| Family | Hypothesis (mechanism) | Grid (configs) | Prediction |
|---|---|---|---|
| A Trend: TSMOM L∈{20,60,120,250}; EMA cross (10/40, 20/50, 20/80, 50/200); stop k∈{2,3,4,6}×ATR20 | Trends persist for weeks-months because policy cycles and hedging flows move slowly | 32 | IS best 0.5-0.9 (selection-inflated), median config 0.1-0.3; OOS 0.2-0.6 (2022 USD/JPY trend helps) |
| B Breakout: Donchian entry N∈{20,55,100}, exit M (20:{10}; 55:{10,20}; 100:{20,50}; or reverse-only), k∈{2,3,4} | Same mechanism as A | 24 | Correlated with A (daily corr > 0.6), similar Sharpe |
| C Mean reversion: RSI2 x∈{5,10,20} & z-score(20) z0∈{1.5,2,2.5}; max hold, 200d trend filter on/off, k | 1-3 day overreactions get absorbed | 48 | IS median <= 0, best ~0.4, breadth < 60% -> no candidate |
| D Session (H1): Asian-range breakout at London open; London first-hour momentum/fade | Order-flow imbalance at the London open | 20 | Net negative for most configs after costs -> no candidate |
| E Carry: hold sign(r_base - r_quote) if abs > tau∈{0.25,1,2}%; trend filter {none, mom60, mom120}; k∈{3,5} | High-yielders earn a crash-risk premium | 18 | Pure carry IS 0.0-0.4 (2013-15 commodity-FX slump hurts); with trend filter 0.3-0.6 |
| F Calendar (negative control): USD weekday effect; USD month-end/start | None credible — this is data mining on purpose | 14 | Whatever wins IS fails OOS (< 0.2). If F passes OOS, distrust the whole pipeline |

**Engine canaries (must pass before any strategy result counts):** C1 oracle (tomorrow's direction) Sharpe > 3 on every pair; C2 random + costs: mean pair Sharpe in (-1.2, 0), none > 1.2; C3 random frictionless: abs(mean) < 0.2, and costs strictly worse; C4 one-day-stale oracle: abs(Sharpe) < 1.5; C5 buy-and-hold EURUSD sign = price-move sign; C6 one-bar round trip pays exactly half-spread in + half-spread out + 2×0.2 pip; C7 a 1-pip stop gets hit > 80% of the time at about -1.2R.

**Selection rule IS → OOS (per family, max 1 candidate):** highest IS portfolio Sharpe among configs with (1) Sharpe >= 0.4, (2) >= 60% of pairs net positive, (3) median Sharpe of one-step grid neighbours >= 0.5× own, (4) stress (2× spread, 0.5 pip slip, 2% swap markup) Sharpe >= 0.2, (5) >= 100 trades. Deflated Sharpe reported as a diagnostic. No qualifying config → family has no candidate (a valid result).

**OOS verdict (decided now):** PASS = OOS Sharpe >= 0.4 AND stress Sharpe >= 0.2 AND >= 4 of 7 positive years AND max drawdown <= 2.5× IS max drawdown. STRONG = PASS + OOS t-stat >= 2.0. KILL = OOS Sharpe < 0.2. If >= 2 pass, also test the equal-risk ensemble (prediction: ensemble Sharpe > best single). Only PASS candidates go to the demo bot. If none passes, no bot is presented as profitable.

**Demo forward test (one-way-door guard before any real money):** review at 50 trades or 3 months. Kill if cumulative R is below the 5th percentile of the backtest's distribution for the same number of trades, or if average cost per trade is > 1.5× the model's.


**Engine & data validation log (appended 2026-11-25, before any strategy sweep):**

- *Data.* FXCM publishes 25 of the 28 pairs (CHFJPY, EURCAD, GBPAUD: 404 at source). ~49.5k in-sample H1 bars per pair. Found bid > ask on ~97% of CADCHF/NZDCHF bars in 2012-2014 and on ~5% of bars elsewhere (0.2-pip crossings at bar close). First cleaning pass **dropped** them, which punched 38% holes into CADCHF/NZDCHF - caught by the row counts. Fix: keep the (sound) mid, rebuild bid/ask with the pair's 90th-percentile spread (conservative). Execution delay for daily strategies, by the pre-set rule: median open spread at NY 17:00 = 5.9x normal, 18:00 = 2.9x, **19:00 = 1.33x -> delay = 2 bars**.
- *Canaries, first run: 3 FAILED* (C1, C2, C3b) -> every daily strategy traded zero times. Cause: `daily_to_h1` built its index from `.values`, which strips the UTC timezone, so 0% of daily signals matched the H1 grid - a silent failure (no error, just no trades). Fixed; regression canary C0 added (mapping share 99.96%).
- *Canaries, second run: 2 FAILED, both were wrong predictions, not engine bugs* (each diagnosis tested before accepting it):
  - C1 (oracle Sharpe > 3 on every pair) failed on EURCHF only (1.85). Hypothesis "SNB-peg days were tiny" was **wrong** (peg-era daily range 47 pips = 2017's). Real cause: one day, the 2015-01-15 SNB de-peg, returned +55% and dominates the standard deviation; without it Sharpe = 10.5. Canary now measured without each pair's best day.
  - C4 (stale oracle abs(Sharpe) < 1.5 with costs) failed at -3.16. Cause: cost drag from flipping daily at the rollover (3.5%/yr), amplified across 25 pairs; frictionless it is -0.26 -> no leaked information. Canary now isolates lookahead (frictionless).
- *Known engine limitation found:* intrabar stops fill at the stop price. In a flash gap (SNB 2015: stops filled 1,000+ pips away) real losses are far larger. Backtests therefore understate tail risk; the final candidate gets an explicit gap-risk check.
- All 9 canaries pass. OOS (2020+) data encrypted; the latest bar visible to research is 2019-12-31 19:00 UTC.

```
RESULT       0 of 156 pre-registered configs passed the in-sample screen; none even
             reached IS Sharpe 0.4. Candidate list frozen EMPTY -> OOS data stays sealed
             (nothing to test; unsealing would only invite post-hoc fishing).
               trend      32 cfg  best -0.13  median -0.40  0% positive   (predicted best 0.5-0.9: WRONG)
               breakout   24 cfg  best -0.12  median -0.38  0% positive   (predicted ~trend: WRONG)
               meanrev    48 cfg  best +0.17  median -0.41  8% positive   (predicted no candidate: HELD)
               session    20 cfg  best -0.50  median -1.35  0% positive   (predicted no candidate: HELD)
               carry      18 cfg  best -0.09  median -0.34  0% positive   (predicted 0.0-0.6: WRONG)
               calendar   14 cfg  best +0.36  median -0.22  29% positive  (negative control: noise, HELD)
             Gross P&L was negative too for trend (costs ~0.07%/yr vs -0.5%/yr) -> not a
             cost artefact: 2012-2019 FX did not reward these rules. Session strategies were
             killed by costs (5-9%/yr). Calendar "winner" = the 2012-19 USD uptrend in disguise.
             Independent engine audit (14 hand-computed tests, refute-prompted): survived on
             lookahead/fills/stops/gaps/swaps/sizing/DST; 2 minor bugs refuted and fixed
             (reversal on a time-exit bar filled 1 bar late; max_dd ignored starting equity).
             Meanrev re-run after the fix: unchanged. Tests kept in tradingbot/research/audit/.
             Caveats: no re-entry after a stop (hurts slow-signal carry/trend); 2012-2019 only,
             no 2008; one cost model; intrabar stops fill at the stop (understates gap risk).
CONCLUSION   KILLED for deployment: no simple rule-based FX strategy here has evidence of an
             edge after retail costs. No bot is presented as profitable. My prior that daily
             trend/carry would show a modest edge was wrong for this period.
PROCEDURE    Do: pre-register grids + selection rule, validate the engine with canaries that
             could kill it, seal OOS, fan out sweeps, audit the engine adversarially - under
             condition: any trading-strategy claim - to get: a result you can trust either
             way, including "no edge" - because canaries + audit caught a silent tz bug that
             made every daily strategy trade zero times, and a 38% data hole, before they
             could produce fake conclusions.
NEXT         Constraint moved from "evidence" to "hypothesis quality": the cheap, well-known
             rule families are exhausted on this data. Next questions, cheapest first:
             (1) does a volatility-targeted, always-in, multi-asset trend portfolio (incl. gold,
             indices) differ? (2) is the Daimon engine's own signal set testable through this
             harness? Either must be pre-registered here first.
```


### 2026-12-13 — Crypto "liquidity sweep" long (rule from an Instagram reel): edge or drawing?

**Status: PRE-REGISTERED (committed before any backtest of this rule ran). Results appended below.**

```
CONSTRAINT   Still "evidence of an edge". The user chose Blofin demo (BTC-USDT perps) for
             paper trading and supplied a candidate rule from a reel. The reel shows the rule
             on hand-drawn lines only - zero evidence either way.
QUESTION     Do entries taken after a sweep of a corrective low earn more R per trade than
             random long entries with the same stop/target geometry, after fees + funding?
HYPOTHESIS   If stops cluster below a higher low inside an uptrend, then a dip below it that
             closes back inside marks forced selling that is exhausted, so the trend resumes -
             because liquidity taken below the low removes the sellers.
```

**Rule, made exact (4h bars, signals at bar close, fill at next bar's open):**
1. Pivot low/high = lowest low / highest high of the n bars on each side; usable only n bars later.
2. Impulse = latest confirmed pivot low L0 -> later confirmed pivot high H1, with H1 - L0 >= a x ATR(14).
3. Corrective low = first confirmed pivot low L1 after H1 with L0 < L1 < H1.
4. Sweep = a later bar trades below L1. Entry signal = a bar closes back above L1 within m bars of the
   first sweep bar (the sweep bar itself counts). Enter long at the next open.
5. Stop = lowest low since the sweep began - 0.1 x ATR. Target = H1. Skip if (target-entry)/(entry-stop) < 1.
6. Setup dies if any bar closes below L0, trades above H1 before entry, or the m-bar window lapses.
   One position per symbol. Risk 1% of equity per trade. If stop and target fall in one bar: stop first.
7. `side=both` adds the exact mirror for shorts (the reel only shows longs).

**Grid (36 configs, fixed now):** n in {2,3,5} x a in {2,3,4} x m in {1,3} x side in {long, both}.
**Data:** Binance spot 4h, BTCUSDT + ETHUSDT (proxy for Blofin perps). In-sample = 2017-08..2022-12.
Out-of-sample = 2023-01 onward - **not downloaded** until the candidate is frozen and committed.
**Costs:** 0.06% taker fee + 0.02% slippage per side; funding 0.01% per 8h on notional (paid by longs,
received by shorts). Stress = 2x fee and slippage.

**Baseline that can kill it (checks the losers):** 1,000 runs of random long entries - same symbols,
same period, same number of trades, each using a stop distance and reward:risk drawn from the strategy's
own trades. Crypto rose a lot in-sample, so any long rule looks good; the rule must beat random longs.

**Predictions:** in-sample mean R per trade between -0.05 and +0.15 for long-only; `both` worse than
`long`; best config looks good (selection among 36) but the median config sits near the random-long
baseline (within its 10th-90th percentile). I expect **no candidate** under the rule below (60% confident).

**Selection (max 1 candidate):** highest in-sample mean R among configs with (1) >= 60 trades,
(2) mean R > 0 on BTC and on ETH separately, (3) mean R above the 95th percentile of its random-long
baseline, (4) stress mean R > 0, (5) median mean-R of one-step grid neighbours >= 0.5 x own.
**OOS verdict:** PASS = mean R > 0 with t >= 1.5 AND above the 90th percentile of the OOS random-long
baseline AND stress mean R > 0. KILL = mean R <= 0.

**Paper trading is decided now, independent of the result:** the user asked for a Blofin demo bot. It
runs with the candidate if one passes; otherwise with the reel's plain reading (n=3, a=3, m=3, long) and
is labelled "expected to fail". Kill review at 30 trades or 3 months: stop if cumulative R is below the
5th percentile of the backtest's distribution for that many trades. Demo funds only.

```
RESULT       0 of 36 configs qualified; 0 of 36 beat the 95th percentile of random entries.
             Median mean R = -0.10 per trade; 5 of 36 positive, best +0.07 (t = 0.49).
             Reel's plain reading (n3 a3 m3 long): 150 trades, mean R -0.105, win rate 25%,
             75% stopped out; BTC +0.26R/trade but ETH -0.47R/trade -> not a stable effect.
             Slower pivots (n=5) were worst (-0.12 to -0.42). Random entries with the same
             stop/target geometry: median about -0.03 to -0.17 R (pure cost drag).
             Predictions: "no candidate" HELD. "long-only mean R in -0.05..+0.15" mostly WRONG
             (17 of 18 long configs were below it). "`both` worse than `long`" WRONG: adding
             the mirrored shorts helped (2018 and 2022 bear markets).
             Self-tests passed before the run: signals unchanged when future bars are removed
             (6 cuts), cost accounting equals a hand calculation, one position at a time.
             OOS (2023+) was never downloaded: no candidate to test.
CONCLUSION   KILLED as an edge: sweeping a corrective low and closing back inside did not beat
             random entries on BTC/ETH 4h, 2017-2022. The reel teaches a drawing, not a result.
PROCEDURE    Do: compare any entry rule against random entries with the SAME stop/target
             geometry - under condition: the market drifted (crypto) or the rule has asymmetric
             exits - to get: the entry's own contribution - because win rate and R:R alone
             (25% wins at 3.7:1 here) look tradable while the entry adds nothing.
NEXT         Forward test on BloFin demo with the reel default (bot_config.json), labelled
             expected-to-fail, as pre-registered. Constraint is still hypothesis quality.
```


### 2026-12-24 — Multi-asset trend (FX + gold/silver + indices), one fixed rule: tradable at retail CFD costs?

**Status: PRE-REGISTERED (committed before this rule was run). Results appended below.**

```
CONSTRAINT   Still "evidence of an edge". 0/156 FX-only and 0/36 crypto configs passed. This is question (1)
             from the 2026-11-24 NEXT line.
QUESTION     Does ONE volatility-targeted, always-in trend rule on 14 markets earn net Sharpe >= 0.4 after
             retail CFD costs, 2007-06 to 2026-12-23?
HYPOTHESIS   If trend is spread over FX, metals and indices, then it beats FX-only trend - because the
             markets trend at different times, so the same weak edge is diversified over more bets.
```

**Rule (one config, no grid).** Markets: EURUSD GBPUSD USDJPY AUDUSD USDCAD USDCHF NZDUSD, gold, silver,
US500, US100, DE40, UK100, J225. Signal = average of sign(return over 21, 63, 252 days). Weight = signal x
(10% / annualised 60-day EWMA vol) x 2.5 / 14. Total gross exposure capped at 5x equity. Rebalance weekly:
signal from the last close of the week, filled one full trading day later.

**Data:** Yahoo daily closes, FRED short rates. One-day FX/metal spikes > 5% that reverse by > 80% the next day are
treated as bad ticks. NZ rate series ends 2024-12 (held flat after).

**Costs.** One-way spread+slippage: FX 1bp, gold 2bp, silver 8bp, indices 2bp. Overnight financing: short rate
plus a broker markup per year on BOTH sides: FX 1%, metals and indices 4%. Assumed dividends: US500 2%, US100 1%,
UK100 3.7%, J225 1.8%, DE40 0 (total-return index). Stress = 2x spreads and +1%/yr markup.
Diagnostic only (cannot make it pass): futures-like costs, markup 0.3%.

**Baselines:** (a) 1,000 runs with each market's signal shifted in time by a random offset (same persistence, no
information); (b) always-long with identical sizing - trend must not just be "own stocks and gold".

**Verdict, fixed now.** PASS = net Sharpe >= 0.4 AND positive in both 2007-2014 and 2015-2026 AND stress
Sharpe >= 0.2 AND above the 95th percentile of baseline (a). STRONG = PASS + t >= 2 + Sharpe above (b).
KILL = net Sharpe < 0.2. Between = WEAK. No re-tuning after seeing the result.

**Predictions:** net Sharpe 0.15-0.45, best in 2008/2014/2022, max drawdown 15-30%; financing markup is the biggest
cost. 35% chance of PASS. **Honesty note:** published research on trend (e.g. to 2012) is known to me, so this is
not a blind test; and it looks at 2020+ daily FX, which the FXCM study keeps sealed - that sealed set is
therefore no longer clean for daily FX trend.

**Decided now:** the demo bot is built whatever the verdict, demo funds only, labelled with the verdict.

```
RESULT       KILL. Net Sharpe -0.19 (t -0.85), -2.0%/yr, max drawdown -53%. 2007-14 +0.26, 2015-26 -0.52.
             Stress -0.42. Below always-long (+0.12). Above the 95th percentile of time-shifted signals (-0.06).
             Per year: price moves +1.8%, carry +0.1%, broker financing markup -3.1%, spreads -0.5%.
             Before costs Sharpe +0.22; with futures-like costs +0.11. FX alone -0.08 net.
             Predictions: "0.15-0.45" WRONG; "drawdown 15-30%" WRONG; "financing is the biggest cost" HELD;
             "best in 2008/2014/2022" WRONG for 2014 and 2022 (both negative).
             Data check after the result: Yahoo has one bad EURUSD tick (2008-12-08, +15%) the cleaner missed.
             Same rule on Federal Reserve FX rates: Sharpe -0.23, same verdict. The first run's per-class figures
             were NaN from a masking bug; fixed, no other number changed.
CONCLUSION   KILLED. The signals beat shifted ones, but the edge before costs is too small to pay retail CFD
             financing. Cheaper execution alone does not rescue it.
PROCEDURE    Do: price the overnight financing before testing a rule that holds positions for weeks - under
             condition: CFDs - to get: an early kill, because ~3%/yr of drag needs a gross Sharpe near 0.8 to pass.
NEXT         (1) Does any rule that is flat overnight beat spread costs? The London-session family already failed, so
             it needs a new mechanism, not a new parameter. (2) Can the owner name one specific trader or method
             precisely enough to test? Either gets pre-registered here first.
```
