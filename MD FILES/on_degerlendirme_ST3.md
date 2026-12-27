# Strategy v3 — Pre-Implementation Quantitative Review

**File:** `d:\2- clime-uygulamalari\fibabanka\on_degerlendirme_ST3.md`  
**Purpose:** Strict pre-evaluation of proposed Strategy v3 rules BEFORE any code modification or backtest execution.  
**Status:** Awaiting review and approval. No `.py` files have been modified for v3 yet.

---

## 01. Data Review & Context

### What we know from previous backtests (`backtest_results.md`)

| Metric | Baseline | v2 Strict | Interpretation |
|--------|----------|-----------|----------------|
| Period | 2025-12-25 to 2026-12-24 (364 days) | 2026-01-02 to 2026-12-14 (~347 days) | Same regime, overlapping |
| Universe | BIST 100 (100 stocks) | BIST 100 (46 traded; 54 zero trades) | v2 eliminated 54% of universe |
| Total trades | 1,086 | 66 | v2: −94% trade frequency |
| Win rate (%) | 51.29 | 48.48 | Both below 55%, neither decisive |
| Avg R-multiple | −0.091 | −0.121 | **Negative expectancy in both** |
| Median R-multiple | +0.026 | −0.017 | v2 median flipped negative |
| Profit factor | 0.81 | 0.66 | Both < 1.0 (losing systems) |
| Max drawdown (R) | −127.0 | −14.09 | v2 reduced DD by 89% |
| Best trade (R) | +7.43 | +2.10 | v2 capped upside |
| Worst trade (R) | −13.13 | −1.26 | v2 capped downside |

**Core problem established:** The baseline strategy has **negative expectancy** (−0.091 avg R, PF 0.81). v2 strict rules improved drawdown but **worsened** profitability metrics. Any v3 proposal must address the R-multiple asymmetry problem, not just reduce trade count.

---

## 02. Rule-by-Rule Critique

### Rule 1 — Market Regime Filter: XU100 close > EMA50 for new AL signals

**Strengths:**
- Prevents new buys during broad market downtrends (index below EMA50)
- Reduces correlation to systemic drawdowns
- Simple, transparent, easy to implement

**Risks / Flaws:**
- **Whipsaw risk:** BIST 100 (XU100) is highly volatile; EMA50 crossovers can generate false regime signals during sideways/transition markets
- **Sector rotation blindness:** Individual stocks can enter strong uptrends while XU100 is still below EMA50 (e.g., sector-specific news, currency effects). This filter would block valid stock-level breakouts
- **No hysteresis:** No buffer zone or confirmation period. A single day close below EMA50 blocks all entries; a single day above re-enables them. This can cause rapid on/off switching
- **Lookback dependency:** EMA50 on XU100 depends on data quality and adjustment (splits, dividends). Not validated in current codebase

**Verdict:** Reasonable concept but needs hysteresis (e.g., require 2 consecutive days close > EMA50, or use EMA200 for regime definition instead of EMA50).

### Rule 2 — Trend Breakout Entry: close > EMA50, EMA12 > EMA50, CCI crosses above 0, 45 ≤ RSI ≤ 70, RVOL ≥ 1.2

**Strengths:**
- Multiple confluence filters reduce false breakouts
- `close > EMA50 AND EMA12 > EMA50` aligns with baseline `guclu_trend` concept
- RSI guard (45–70) avoids buying at extremes
- RVOL ≥ 1.2 (less strict than v2's 1.5) provides volume confirmation without being as restrictive

**Risks / Flaws:**
- **Overly restrictive combination:** Requiring ALL of: close > EMA50 + EMA12 > EMA50 + CCI cross above 0 + RSI 45–70 + RVOL ≥ 1.2 simultaneously is extremely selective. v2 with just 3 filters reduced trades by 94%. Adding 2 more filters (CCI cross, XU100 regime) could reduce tradeable opportunities to near-zero
- **CCI crosses above 0 is lagging:** By the time CCI crosses above 0 from below, price has often already moved significantly. Combined with `close > EMA50`, you're buying momentum breakouts that may already be extended
- **RSI 45–70 excludes strong momentum breakouts:** Many strong trending stocks enter with RSI immediately > 70. This range may capture only the "middle" of moves, missing early acceleration and late-stage parabolic moves
- **RVOL ≥ 1.2 threshold:** Arbitrary parameter. No walk-forward optimization shown. At CCI cross moments, volume may not spike exactly on that day
- **No consideration of baseline problem:** Baseline already had negative expectancy. Adding more entry filters without fixing exit asymmetry won't solve negative expectancy

**Verdict:** High risk of over-filtering. Likely to produce very few trades (possibly < 20/year across BIST 100), making statistical significance impossible.

### Rule 3 — ATR Initial Stop: Entry − (2.0 × ATR14)

**Strengths:**
- Volatility-adaptive (better than fixed "previous 5-day low" from baseline)
- Accounts for each stock's individual volatility profile
- 2.0 × ATR is a standard, defensible multiplier

**Risks / Flaws:**
- **ATR14 on daily BIST charts can be extremely wide** for high-volatility stocks (BRYAT, EGEEN, etc.). A 2× ATR stop may be 15–25% away from entry, requiring very small position sizes
- **No support/resistance consideration:** ATR-based stops ignore technical structure. A stop at Entry − 2×ATR may sit below obvious support, or above it, with no logic tying stop to market structure
- **Gap risk:** BIST has significant overnight gap risk. ATR stop can be gapped through, resulting in slippage worse than the calculated R
- **Inconsistent with exit rule (Rule 4):** If exit is `close < EMA12`, and EMA12 is typically closer to price than 2× ATR14 below entry, the ATR stop will rarely be the actual exit. This makes ATR stop largely ornamental

**Verdict:** Reasonable concept but needs calibration to BIST volatility. Should be tested against alternative stop methods (previous swing low, Chandelier, % ATR). Must verify that ATR stop is actually hit before EMA12 exit in a meaningful % of trades.

### Rule 4 — Trailing Exit: Remove SMA20 target and 15-day time limit; exit ONLY on initial stop OR when close < EMA12

**Strengths:**
- Lets winners run (no arbitrary profit target)
- Removes arbitrary 15-day time limit that forced exits regardless of trend
- Dynamic trailing via EMA12 adapts to trend strength

**Risks / Flaws (CRITICAL):**
- **`close < EMA12` is an extremely tight exit:** EMA12 is a fast moving average. In any normal trend pullback, price will breach EMA12 briefly. This will convert many potential winners into small losers or breakeven trades
- **No profit-taking mechanism:** Without a target, you give back all gains when EMA12 is eventually violated. In strong trends, EMA12 trails far behind price, so you give back a large portion of the move
- **Contradiction with entry regime:** Entry requires `EMA12 > EMA50` (strong uptrend), but exit triggers on `close < EMA12`, which can occur while `EMA12 > EMA50` is still true (minor pullback within uptrend). You're buying "strong trend" but exiting on the first minor retracement
- **ATR stop vs EMA12 conflict:** For most stocks, EMA12 is closer to price than 2× ATR14 below entry. The EMA12 exit will trigger first in most cases, rendering the ATR stop irrelevant as a downside protector
- **No time stop means dead capital:** Without a time limit, losing positions that drift sideways below entry but above EMA12 can tie up capital indefinitely (though EMA12 would likely exit on a close below it)


---

## 03. Logical Contradictions Identified

| # | Contradiction | Explanation |
|---|--------------|-------------|
| 1 | Entry regime vs. exit trigger | Entry requires `EMA12 > EMA50` (strong uptrend), but exit fires on `close < EMA12` which can happen while `EMA12 > EMA50` still holds. Exiting on minor retracement within an uptrend regime. |
| 2 | ATR stop is likely unreachable | For most BIST stocks, `EMA12` distance from entry < `2 × ATR14` distance. EMA12 exit triggers before ATR stop in most cases. ATR stop becomes decorative. |
| 3 | CCI cross above 0 + close > EMA50 = late entry | By the time both conditions met, price already above EMA50 AND momentum positive. Buying after the move started, reducing R-multiple of winning trades. |

---

## 04. Overfitting & Parameter Risks

| Risk | Detail |
|------|--------|
| Hand-picked parameters | `2.0 × ATR14`, `EMA12`, `EMA50`, `RVOL ≥ 1.2`, `RSI 45–70`, `CCI > 0` appear intuitively selected without walk-forward optimization or parameter sensitivity testing |
| No regime-specific adaptation | Same parameters applied to high-volatility (BRYAT, EGEEN) and low-volatility (TUPRS, AKBNK) stocks without adjustment |

---

## 05. Exit Strategy Flaws (Deep Dive)

### Flaw A: `close < EMA12` as sole trailing exit
EMA12 on daily charts is very responsive. In BIST's volatile environment, intraday wicks below EMA12 followed by recovery will trigger exits on the close if close < EMA12.
- **Consequence:** Winning trades get cut short. Baseline had best trades at +7.43 R (with SMA20 target). v3 removes targets, so best trades likely cap at +2 to +3 R before EMA12 violation.
- **Evidence:** v2 strict already showed best trade +2.10 R vs baseline +7.43 R. Removing targets entirely will likely cap best trades even lower.

### Flaw B: No partial profit taking

---

## 06. Concrete Adjustment Recommendations

**Entry adjustments:**
1. Relax the filter stack: Reduce from 5 simultaneous conditions to 3–4. Example: `close > EMA50 + EMA12 > EMA50 + RVOL ≥ 1.2` (drop CCI cross and/or RSI range).
2. Widen RSI range: `40 ≤ RSI ≤ 75` instead of `45–70`, or remove upper bound for momentum breakouts.
3. Add hysteresis to XU100 regime: Require XU100 close > EMA50 for 2 consecutive days before enabling entries; require 2 consecutive days below to disable.
4. Consider EMA200 instead of EMA50 for regime filter: Slower, fewer whipsaws.

**Stop/exit adjustments:**
5. Replace single EMA12 exit with multi-layer exit: Initial stop = `min(Entry − 2×ATR14, previous swing low)`; Trailing stop = EMA20 or EMA25; Partial profit = close 50% at 2R, move stop to breakeven, trail remainder with EMA25.
6. Re-add a time stop: Max 20–25 days in trade; if not profitable, exit regardless.
7. Make ATR stop meaningful: Ensure ATR stop is tighter than EMA trailing stop so it actually protects capital. Or use ATR stop as initial, then switch to EMA trailing after price moves 1R in favor.
8. Add gap-risk handling: If overnight gap below stop, exit at gap open (market order), not at stop level.

---

## 07. Final Verdict

**Strategy v3 as proposed is not recommended for implementation in its current form.**

**Primary concerns:**
1. Negative expectancy not addressed: Baseline (−0.091 avg R) and v2 (−0.121 avg R) both have negative expectancy. v3 adds more entry filters without fixing exit asymmetry or improving win/loss magnitude ratio.
2. Over-filtering: The combination of XU100 regime + 5 entry conditions will likely reduce trade frequency to statistically insignificant levels (< 30 trades/year across 100 stocks).
3. EMA12 exit too tight: Will cut winners short and likely produce many small losses from normal pullbacks.
4. Contradictory entry/exit regime: Buying "strong trend" (EMA12 > EMA50) but exiting on first retracement below EMA12.

**Recommended path forward:**
- Fix exit asymmetry first (larger wins, controlled losses) before adding more entry filters.
- Test v3 rules with relaxed parameters (fewer simultaneous conditions, slower trailing EMA, partial profit-taking).
- Require walk-forward parameter optimization before live deployment.

---

**STOP.** No `.py` files have been modified for v3. Awaiting your review and approval of this evaluation before proceeding to implementation and backtesting.

**Risk management adjustments:**
9. Volatility-adjusted position sizing: Size positions so that `2 × ATR14` risk = fixed % of capital (e.g., 1% per trade). Normalizes risk across high/low volatility BIST stocks.
10. Maximum concurrent positions: Limit to 10–15 positions to avoid over-concentration.

**Validation adjustments:**
11. Walk-forward optimization: Test parameter combinations on rolling 6-month windows.
12. Minimum trade count requirement: Require ≥ 100 trades in backtest for statistical significance; if v3 produces fewer, relax filters.
No mechanism to book partial profits at 1R, 2R, etc. All capital remains exposed until EMA12 violation. Increases risk of round-tripping winners.

### Flaw C: ATR stop not integrated with position sizing
ATR stop width varies wildly across BIST 100. Without volatility-adjusted position sizing, high-ATR stocks get tiny positions and low-ATR stocks get large positions, but risk per trade is not normalized.

### Flaw D: No time stop
Removing 15-day time limit means capital can be tied in non-trending stocks. Combined with EMA12 exit, a stock that drifts sideways below entry but above EMA12 holds capital indefinitely.
| BIST-specific risks ignored | High overnight gap risk, currency risk (USD/TRY), low liquidity in smaller BIST 100 names, single-day price limits (±10% or ±20% circuit breakers) not accounted for in stop logic |
| Small sample risk | If v3 produces < 50 trades/year across BIST 100 (likely given filter stacking), results will not be statistically significant |
| Look-ahead risk | Parameters chosen after seeing baseline/v2 results = implicit overfitting to this specific 1-year window |
| 4 | RVOL ≥ 1.2 at CCI cross moment | Volume spikes often precede/coincide with price breakouts, not with CCI zero-line crosses (lagging). Requiring both simultaneously filters out valid entries where volume led price. |
| 5 | XU100 regime filter + individual stock breakout | Market-wide filter blocks stock-specific breakouts before index confirmation. Contradicts trading individual stock momentum. |
**Verdict:** The EMA12 exit is likely too aggressive for a breakout strategy. Removing all profit targets while using a fast trailing average creates a "small wins, controlled losses" profile that may still have negative expectancy if wins are too small.