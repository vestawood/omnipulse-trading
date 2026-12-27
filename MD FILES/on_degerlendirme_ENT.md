# Strategy v3 — Personal Setup Pre-Integration Review (`ENT`)

**File:** `d:\2- clime-uygulamalari\fibabanka\MD FILES\on_degerlendirme_ENT.md`  
**Purpose:** Evaluate how to integrate Revised Strategy v3 into existing personal files (`analiz.py`, `aday.py`, `uyari.py`, `portfoy.json`) for daily BIST 100 scanning and Telegram alerts.  
**Status:** PRE-INTEGRATION REVIEW ONLY. No `.py` files modified yet. Awaiting review before implementation.

---

## 01. Current Architecture Overview

### Existing files involved

| File | Current role | Relevance to v3 |
|------|-------------|-----------------|
| `analiz.py` | Core analysis functions: `gunluk_sinyal`, `gunluk_backtest`, indicators (EMA, CCI, RSI, Bollinger), `gunluk_backtest_v3` (already added) | v3 signal generation + backtest engine |
| `aday.py` | Candidate scanning: `tara()`, `_degerlendir()`, `gunluk_sinyal` wrapper, `evren()` universe | Daily scan for v3 AL signals across BIST 100 |
| `uyari.py` | Telegram bot, position tracking, alerts, `portfoy.json` I/O, `degerlendir()`, `bildirimler()` | Position state tracking + Telegram alerts for +2R / EMA25 exits |
| `portfoy.json` | User portfolio: transactions (`islemler`), targets (`hedefler`) | Persistent storage of open positions, entry price, stop, lot, state |
| `hisseler.txt` | Watchlist of stocks to monitor | Universe for daily scanning |
| `telegram_ayar.json` | Telegram bot token + chat_id | Alert delivery channel |

---

## 02. Signal Generation: `analiz.py` + `aday.py`

### 2.1 XU100 Regime Filter (2-day hysteresis)

**Where:** `analiz.py` → `xu100_regime_ok()` (already implemented) + `_align_xu100()` (already implemented)

**Logic:**
- Fetch XU100 daily OHLCV once per scan cycle
- Compute EMA50 on XU100 close
- Regime = `True` only when XU100 close > EMA50 for **2 consecutive trading days**
- Regime = `False` when XU100 close < EMA50 for 2 consecutive days (hysteresis prevents whipsaws)
- Align XU100 regime dates to each stock's date index

**Integration point:** `gunluk_backtest_v3()` already accepts `xu100_df` parameter. For live scanning, `aday.py` should fetch XU100 once, compute regime, pass to per-stock signal check.

### 2.2 Entry Conditions (streamlined, avoiding over-filtering)

**Where:** `analiz.py` → `gunluk_backtest_v3()` entry logic

**Conditions (ALL must be true):**
1. `close > EMA50` — price above long-term trend
2. `EMA12 > EMA50` — short-term momentum aligned with trend
3. `40 <= RSI <= 75` — momentum not oversold, not excessively overbought
4. `RVOL >= 1.2` — volume at least 1.2× 20-day average
5. `xu_ok[i] == True` — XU100 regime filter passed (2-day hysteresis)

**Entry price:** Next day's open (`o[i + 1]`)
**Initial stop:** `entry − 1.5 × ATR14`
**Gap handling:** If next day open < stop, exit at open price (realistic gap slippage)

### 2.3 `aday.py` changes needed

Currently `aday.py` calls `A.gunluk_sinyal(df)` and `A.gunluk_backtest(df)`. For v3:

| Current | v3 Required |
|---------|-------------|
| `gunluk_sinyal(df)` — dip-reversal CCI rule | New `gunluk_sinyal_v3(df, xu_ok)` — v3 entry rule |
| `gunluk_backtest(df)` | `gunluk_backtest_v3(df, xu100_df=xu100)` — already exists |
| No XU100 fetch | Fetch XU100 once per scan, compute regime, pass to all stocks |
| No RVOL in signal | RVOL >= 1.2 already in `gunluk_backtest_v3` entry logic |

**New function needed in `analiz.py`:** `gunluk_sinyal_v3(df, xu_ok_bool) -> dict | None`  
Returns `{"tetik": "AL", "etiket": "...", "entry": float, "stop": float, "risk": float}` or `None` if no signal.


---

## 03. Position State Tracking: `portfoy.json` + `uyari.py`

### 3.1 Position state fields needed in `portfoy.json`

Each open position needs to track v3-specific state:

```json
{
  "islemler": [
    {
      "id": 1,
      "tarih": "2026-12-24",
      "kod": "ASELS",
      "yon": "AL",
      "lot": 1000,
      "fiyat": 85.50,
      "komisyon": 0.00125,
      "strategy": "v3",
      "entry": 85.50,
      "stop": 82.30,
      "atr": 2.13,
      "risk": 3.20,
      "entry_date": "2026-12-24",
      "partial_exited": false,
      "reached_1r": false,
      "days_held": 0,
      "stop_source": "atr14"
    }
  ],
  "hedefler": {
    "ASELS": {
      "stop": 82.30,
      "hedef": null,
      "v3_state": "open",
      "partial_lot": 500,
      "breakeven_stop": 85.50,
      "ema25_trailing": true
    }
  }
}
```

### 3.2 State machine for each position

| State | Trigger | Action | Telegram Alert |
|-------|---------|--------|----------------|
| `OPEN` | Just entered | Track daily: check +1R, +2R, EMA25 | None (entry already logged) |
| `REACHED_1R` | High >= entry + 1.0×risk | Set `reached_1r = true` (for time-stop logic) | None |
| `PARTIAL_2R` | High >= entry + 2.0×risk | Sell 50% at +2R, move stop to entry (breakeven), set `partial_exited = true` | 🔔 "SELL 50% at +2R, stop → breakeven" |
| `TRAILING_EMA25` | After partial exit, close < EMA25 | Sell remaining 50% at close | 🔔 "EXIT REMAINDER: close < EMA25" |
| `STOP_HIT` | Low <= stop (before +2R) | Exit 100% at stop | 🔔 "STOP HIT: full exit" |
| `GAP_STOP` | Open < stop | Exit at open price | 🔔 "GAP STOP: exit at open" |
| `TIME_STOP` | 20 days held, not reached +1R | Exit at close | 🔔 "TIME STOP: 20 days, no +1R" |
| `CLOSED` | Any exit | Remove from active positions | None |


---

## 04. `uyari.py` Integration Points

### 4.1 Daily scan function (new)

Add `v3_daily_scan(ayar, tg, chat_id)` to `uyari.py`:
1. Load `hisseler.txt` watchlist (or BIST 100 `evren.txt`)
2. Fetch XU100, compute 2-day hysteresis regime
3. For each stock: fetch daily data, check `gunluk_sinyal_v3` entry conditions
4. If AL signal: check capital/risk limits, calculate lot, write to `portfoy.json`, send Telegram alert

### 4.2 Position monitoring (extended `degerlendir()`)

In `uyari.py` `degerlendir()`, for each open position in `portfoy.json`:

```
FOR each open position:
  1. Fetch latest daily OHLCV
  2. Update days_held counter
  3. Check +1R: if high >= entry + 1.0*risk and not reached_1r → set flag
  4. Check +2R (if not partial_exited):
     - If high >= entry + 2.0*risk:
       → Sell 50% at +2R
       → Move stop to entry (breakeven)
       → Set partial_exited = true
       → Telegram: "🔔 +2R reached: selling 50%, stop → breakeven"
  5. Check EMA25 trail (if partial_exited):
     - If close < EMA25:
       → Sell remaining 50% at close
       → Telegram: "🔔 EMA25 breach: exiting remainder"
  6. Check initial stop (if not partial_exited):
     - If low <= stop → exit 100% at stop
     - If open < stop → gap stop, exit at open
     - Telegram: "🔔 STOP HIT: full exit"
  7. Check time stop (if not reached_1r and days >= 20):
     → Exit at close
     → Telegram: "🔔 TIME STOP: 20 days, no +1R"
```

### 4.3 Telegram alert message templates

| Event | Template |
|-------|----------|
| New entry | `🟢 v3 AL: {kod} @ {fiyat}, stop={stop}, lot={lot}, risk={risk_pct}%` |
| +2R partial | `🔔 +2R: {kod} satış %50, stop→maliyet (breakeven)` |
| EMA25 exit | `🔔 EMA25: {kod} kalan %50 çıkış @ {fiyat}` |
| Stop hit | `🔴 STOP: {kod} çıkış @ {fiyat}, R={r_multiple}` |
| Gap stop | `⚠️ GAP STOP: {kod} açılış < stop, çıkış @ {fiyat}` |
| Time stop | `⏰ TIME STOP: {kod} 20 gün, +1R yok, çıkış @ {fiyat}` |

---

## 05. Data Flow

```
Daily Scan Cycle (18:30 after close)
    │
    ▼
Fetch XU100 → Compute EMA50 → 2-day hysteresis regime
    │
    ▼
For each stock in hisseler.txt / evren.txt:
    │
    ▼
Fetch daily OHLCV → Compute EMA50/EMA12/EMA25/RSI/ATR14/RVOL
    │
    ▼
Check entry: close>EMA50 AND EMA12>EMA50 AND 40<=RSI<=75 AND RVOL>=1.2 AND xu_ok
    │
    ├─ NO → Skip
    │
    ├─ YES → Calculate lot (1% capital risk), check capital limits
    │         │
    │         ▼
    │         Write to portfoy.json (islemler + hedefler)
    │         Send Telegram: "🟢 v3 AL"
    │         │
    │         ▼
    │     Next day: Position monitoring
    │         │
    │         ▼
    │     Check exits: +2R / EMA25 / Stop / Gap / Time
    │         │
    │         ▼
    │     Update portfoy.json, send Telegram alerts
    │
    ▼
End of cycle
```


---

## 05. Risk Management Rules (Personal)

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Capital risk per trade | 1% of kasa | Consistent with existing `risk_yuzde` |
| Max concurrent positions | 10–15 | Avoid over-concentration |
| Commission | 0.25% round-trip | Already verified profitable (PF 2.62 net) |
| Position sizing | `lot = (kasa * 1%) / (1.5 * ATR14)` | Volatility-adjusted |
| Max position size | 25% of kasa | Existing `tek_hisse_yuzde` limit |

---

## 06. Files to Modify (Implementation Order)

| Priority | File | Change |
|----------|------|--------|
| 1 | `analiz.py` | Add `gunluk_sinyal_v3(df, xu_ok)` function (entry signal for live scanning) |
| 2 | `aday.py` | Add v3 mode to `tara()`: fetch XU100, compute regime, call `gunluk_sinyal_v3` |
| 3 | `uyari.py` | Add `v3_daily_scan()` and position monitoring in `degerlendir()` |
| 4 | `portfoy.json` | Add v3 state fields (`partial_exited`, `reached_1r`, `days_held`, `ema25_trailing`) |
| 5 | `telegram_ayar.json` | No change needed (existing bot works) |

---

## 07. Open Questions / Decisions Needed

1. **Watchlist source:** Use `hisseler.txt` (curated) or `evren.txt` (full BIST 100)? v3 backtested on full BIST 100.
2. **Scan timing:** After market close (18:00) using next-day open for entry? Or intraday?
3. **Position sizing:** Fixed 1% capital risk per trade, or ATR-normalized?
4. **Multiple positions in same stock:** Allow re-entry after exit? Cooldown period?
5. **Telegram chat_id:** Single personal chat (already configured) — no multi-user needed.

---

## 08. STOP

**No `.py` files have been modified yet.** This document is a pre-integration review only.  
Awaiting your review and approval before proceeding to implementation of `gunluk_sinyal_v3`, `aday.py` v3 mode, and `uyari.py` position monitoring.

