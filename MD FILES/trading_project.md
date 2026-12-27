# FibaBanka BIST Trading Project — Core Reference

**Path:** `d:\2- clime-uygulamalari\fibabanka\trading_project.md`  
**Purpose:** Single source of truth for strategy logic, current mechanics, and the SaaS development roadmap.

---

## 1. Project Overview

A rule-based BIST (Borsa İstanbul) trading alert system built around **daily (1D) candles** from Yahoo Finance (~15 min delay).  
It scans BIST 100 (and watchlist stocks), generates AL/SAT/IZLE signals, computes stop/hedef plans, runs Monte Carlo simulations, and sends Telegram alerts. Core files: `analiz.py`, `aday.py`, `uyari.py`, `gosterge_ayar.json`.

**Data source:** Yahoo Finance daily OHLCV (`A.yahoo_gecmis`).  
**Universe:** BIST 100 (`analiz.EVREN`) or optional `evren.txt`.  
**Telegram config:** `telegram_ayar.json` (token + chat_id).  
**Portfolio:** `portfoy.json` (transactions, targets).  
**Watchlist:** `hisseler.txt`.

---
## 2. Ignore Files (`.gitignore` & `.clineignore`)

Both files were created in the project root and explicitly hide:

| Pattern | Reason |
|---------|--------|
| `telegram_ayar.json` | Secrets (bot token, chat IDs) |
| `portfoy.json` | User portfolio data |
| `*.bak` | Backup files |
| `*.rar` | Archives |
| `proje_durum-eski.md` | Old project status report |
| `__pycache__/`, `*.pyc`, `.vscode/`, `.idea/`, `.DS_Store` | Standard Python / IDE noise |

---
## 3. Strategy: How Bullish Stocks Are Caught

All rules live in `analiz.py` (`gunluk_sinyal`, lines 708–757) and are filtered/scored in `aday.py` (`_degerlendir`, lines 43–90).

### Indicators (parameters from `gosterge_ayar.json`)

| Indicator | Setting | Role |
|-----------|---------|------|
| EMA50 (`ema_uzun`) | n=50 | Primary trend filter |
| EMA12 (`ema_kisa`) | n=12 | Strong-trend confirmation |
| CCI | n=20, eşik=125 | Dip/peak reversal trigger |
| Bollinger %B | n=20, k=2.0 | Position within bands (0 = lower, 1 = upper) |
| RSI | n=14 | Reporting only (not a decision input) |
| Momentum | n=10 | Reporting only |

### AL (Buy) Signal Rules

**Rule A — Dip Reversal (primary AL):**  
`CCI crosses above -esik (-125)` **AND** close > previous close **AND** close > EMA50 (`trend_yukarı`).  
Confidence: "Orta" if above EMA50; "Düşük (küçük lot)" if below EMA50.  
Stop: lowest Low of previous 5 days.

**Rule B — Trend Pullback (secondary AL):**  
`guclu_trend = close > EMA50 AND EMA12 > EMA50` **AND** `CCI crosses above 0` **AND** `%B < 0.8` **AND** close is rising.  
Stop: lowest Low of previous 5 days. Target: Bollinger middle band (only if above price).

### Plan Mechanics (`alim_plani`, `uyari.py` lines 345–357)

- **Stop:** `min(Low[-6:-1])` — previous 5-day low.
- **Target:** Bollinger middle band (`SMA20`), only if above entry.
- **Lot size:** `min(max_loss // risk, cash // price, cash * single_stock_pct // price)` where `max_loss = cash * risk_pct * market_multiplier`.

### Aday (Candidate) Filters (`aday.py`)

- Signal must be `"AL"` from `gunluk_sinyal`.
- Min 150 days of data (`MIN_GUN`).
- Avg daily turnover ≥ 5,000,000 TL (`MIN_HACIM_TL`).
- Reward/Risk ≥ 1.2 (`MIN_KR`).
- Monte Carlo expected R > 0 (`SIM_YOL=10,000`, `SIM_GUN=15`).
- If trend is down: candidate is **not rejected**, but score ×0.6 and flagged "trend aşağı: küçük lot".

---
## 4. Current Risk Controls: Volume, Index/Trend, Stop-Loss

| Control | Status | Detail |
|---------|--------|--------|
| **Volume confirmation** | Partial | Only in candidate scan (`MIN_HACIM_TL = 5M TL`). Not enforced inside `gunluk_sinyal` for individual watchlist alerts. RVOL parameter exists in `orb_backtest` but defaults to off (`0.0`). |
| **Index / Trend filter** | Yes | `close > EMA50` (`trend_yukarı`) and `EMA12 > EMA50` (`guclu_trend`). BIST 100 (`XU100`) volatility drives a market risk multiplier (`risk_carpani`) that scales position size. Down-trend candidates are penalized (×0.6 score) but not hard-blocked. |
| **Stop-loss** | Yes | Fixed at previous 5-day low. Optional break-even (+1R) exists in `orb_backtest` but is inactive in daily rules. Trailing-stop alert: if price rises >1% above current stop, suggest raising stop (`STOP_ESIK = 0.01`). |

---
## 5. Development Roadmap to SaaS & Higher Signal Accuracy

### Phase 1 — Hardening & Signal Quality (1–2 months)

| Item | Action |
|------|--------|
| Add volume shield to single-stock alerts | Require ≥5M TL avg daily turnover before showing AL on watchlist (currently only in scan). |
| Dynamic CCI threshold | Keep `cci.esik=125` default, but allow per-stock volatility-adjusted threshold. |
| Add RSI guard | AL only if `RSI < 70`; SAT only if `RSI > 30`. |
| VWAP + EMA50 double confirmation | Require `close > VWAP` and `close > EMA50` for AL. |
| Regime-aware simulation | When market multiplier < 1 (high volatility), raise `MIN_KR` to 1.5 and `beklenen_r` floor to 0.25. |
| Persist backtest results | Store per-stock `gunluk_backtest` stats (win rate, avg R) to weight candidate ranking. |

### Phase 2 — Multi-User SaaS Architecture (2–4 months)

| Component | Current | Target |
|-----------|---------|--------|
| Identity | None (single user) | OAuth2 / JWT login; free vs premium plans |
| Data storage | `portfoy.json`, `telegram_ayar.json`, `hisseler.txt` | PostgreSQL: `users`, `portfolios`, `watchlists`, `alerts`, `signals` |
| API | Local Streamlit / CLI | FastAPI or Streamlit Cloud REST API |
| Telegram | Single `chat_id` | Multi-user bot; each user links own `chat_id` |
| Payments | None | Stripe / iyzico monthly subscriptions |
| Security | Token in plain JSON | Encrypted at rest; env vars for secrets |

### Phase 3 — ML & Scaling (4–8 months)

| Item | Action |
|------|--------|
| ML second-layer filter | Random Forest / XGBoost on CCI, %B, RSI, RVOL, sector strength, BIST100 correlation → success probability; low-probability ALs marked 🟡. |
| Market regime flag | XU100 above/below EMA200 + volatility regime → Risk On / Risk Off mode. |
| Intraday ORB integration | Use existing `orb_backtest` / `slot_havuzu` for entry timing and tighter intraday stops. |
| Portfolio optimizer | Modern Portfolio Theory weights respecting `tek_hisse_yuzde` and total risk budget. |
| Backtesting dashboard | Per-user historical performance; compare CCI/stop parameter combinations (A/B testing). |

### Immediate First Steps (next 2 weeks)

1. Wrap `json_oku`/`json_yaz` into a `UserStore` abstraction to isolate user data (prepares for DB migration).
2. Add volume shield check in `uyari.py` `degerlendir()` for watchlist AL signals.
3. Expand `telegram_ayar.json` to a per-user `chat_id` map as an interim step before full DB migration.

---
## 6. Assumptions & Limitations

- Data is Yahoo Finance daily OHLCV with ~15 min delay; not suitable for execution without Fiba terminal confirmation.
- System is **not investment advice**; signals are rule-based pre-screening only.
- Monte Carlo simulation shuffles historical daily bars; it does not model news, gaps, or volatility clustering.
- Stop-loss is static (previous 5-day low); no automatic intra-day exit except manual or trailing alert.
- Trend filter is soft: down-trend stocks are penalized but not excluded from candidate list.

## 7. Baseline Performance (Past 1 Year, BIST 100)

Established using the **existing, unmodified** `gunluk_backtest` / `gunluk_sinyal` dip-reversal rule across all 100 BIST 100 stocks.  
Period: 2025-12-25 to 2026-12-24 (364 days). Source: `baseline_trades.csv`.

| Metric | Value |
|--------|-------|
| Total trades | 1,086 |
| Unique stocks traded | 100 |
| Win rate (%) | 51.29 |
| Average R-multiple | -0.091 |
| Median R-multiple | +0.026 |
| Profit factor | 0.81 |
| Max drawdown (R) | -127.0 |
| Best trade (R) | +7.43 |
| Worst trade (R) | -13.13 |
| Trades per year | ~1,090 |

### Exit-reason breakdown

| Exit reason | Trades |
|-------------|--------|
| Orta Bant (middle-band target) | 543 |
| Stop (previous 5-day low) | 472 |
| Süre (time exit, max 15 days) | 71 |

### Interpretation

- **Win rate is acceptable (~51%)** but **average R is negative (-0.091)**: losses are larger than wins on average.
- **Profit factor 0.81 (< 1.0)**: the system loses money overall at baseline.
- **Max drawdown -127 R**: severe; driven by a few large single-trade losses (e.g., -13.13 R on FENER) and clustered drawdowns.
- Most exits hit the middle-band target (543) vs stop (472), indicating the target is reached more often but the R-multiple asymmetry is unfavorable.

This baseline confirms the need for the Phase 1 improvements in Section 5 (volume shield, dynamic CCI, VWAP+EMA50 double confirmation, regime-aware simulation) before any SaaS rollout.

---

## 8. Strategy v3 Implementation (Personal Tool — Complete)

**Status:** Implemented and dry-run tested. No `.py` files were broken; all existing functionality preserved.

### What was implemented

| File | Change |
|------|--------|
| `analiz.py` | Added `gunluk_sinyal_v3(df, xu_ok_bool)` — v3 entry signal (close>EMA50, EMA12>EMA50, 40≤RSI≤75, RVOL≥1.2, XU100>EMA50 2-day hysteresis, stop=Entry−1.5×ATR14). Added `atr14_daily()`, `xu100_regime_ok()`, `_align_xu100()` helpers. |
| `aday.py` | Added `strategy` parameter to `tara()` (default "v2" for backward compat). Added `v3_tara()` convenience function for full BIST 100 scan. v3 mode uses `gunluk_sinyal_v3` / `gunluk_backtest_v3` with XU100 regime. |
| `uyari.py` | Added `v3_daily_scan(ayar, tg, chat_id)` — scans BIST 100, sends Telegram ALERT-FIRST (no auto-insert to portfoy.json). Added `v3_pozisyon_kontrol(ayar, tg, chat_id)` — monitors open v3 positions: +2R partial exit + breakeven stop, EMA25 trailing exit, gap stop, time stop (20 days). |
| `portfoy_backup.json` | Backup of `portfoy.json` created before any modifications. |

### v3 Signal Rules (live scanning)

1. **Market Regime:** XU100 close > EMA50 for 2 consecutive days (hysteresis)
2. **Entry:** close > EMA50 AND EMA12 > EMA50 AND 40 ≤ RSI ≤ 75 AND RVOL ≥ 1.2
3. **Initial Stop:** Entry − 1.5 × ATR14
4. **Exit:** +2R → sell 50%, stop→breakeven; trail remainder with EMA25; 20-day time stop without +1R

### Alert-First Workflow (No Ghost Positions)

- Daily scan (`v3_daily_scan`) sends Telegram `🟢 v3 AL ADAYI` with entry zone, stop, lot suggestion
- User manually enters position in Fiba terminal, then adds to `portfoy.json` with `strategy: "v3"`
- Position monitoring (`v3_pozisyon_kontrol`) tracks existing v3 positions and alerts on exits
- No automatic writes to `portfoy.json` from scan

### Dry-Run Test Results

- All modules import without errors
- `portfoy_backup.json` matches `portfoy.json` exactly
- `portfoy.json` has 0 v3 positions (clean state)
- `gunluk_sinyal_v3` executes correctly on real data
- No Telegram messages sent, no portfolio changes made

---

## 9. Clean Folder Structure (Post-Cleanup)

**Date:** 27.12.2026  
**Status:** Root folder cleaned; backtest artifacts and old status reports moved to subfolders.

### Root folder (`d:\2- clime-uygulamalari\fibabanka\`)

| File/Folder | Purpose |
|-------------|---------|
| `app.py` | Streamlit web application (includes v3 Tarama tab) |
| `analiz.py` | Core analysis library (includes v3 signal + backtest functions) |
| `aday.py` | Candidate scanning (includes v3 mode) |
| `uyari.py` | Telegram bot (includes v3_daily_scan + v3_pozisyon_kontrol) |
| `portfoy.json` | User portfolio (live data) |
| `portfoy_backup.json` | Backup of portfoy.json (pre-modification) |
| `portfoy.json.bak` | Legacy backup |
| `hisseler.txt` | Watchlist |
| `telegram_ayar.json` | Telegram bot config (token, chat_id) |
| `gosterge_ayar.json` | Indicator display settings |
| `uyari_ayar.json` | Alert settings |
| `uyari_durum.json` | Alert state tracking |
| `uyari_gecmis.csv` | Alert history |
| `trend_cizgileri.json` | Trend line drawings |
| `BIST_Analiz.bat` | Launch app.py |
| `Uyari_Baslat.bat` | Launch uyari.py (fixed path: `D:\2- clime-uygulamalari\fibabanka`) |
| `.gitignore` | Git ignore rules |
| `.clineignore` | Cline ignore rules (includes BACKTEST_FILES/, proje_durum*.md) |

### `BACKTEST_FILES/` subfolder

| File | Purpose |
|------|---------|
| `backtest_v3.py` | Strategy v3 backtest runner (gross) |
| `backtest_v3_net.py` | Strategy v3 backtest runner (net 0.25% commission) |
| `baseline_backtest.py` | Original baseline backtest runner |
| `baseline_backtest_v2.py` | v2 strict mode backtest runner |
| `baseline_trades.csv` | Baseline trade log (gross) |
| `baseline_trades_v2.csv` | v2 trade log |
| `baseline_trades_v3.csv` | v3 trade log (gross) |
| `baseline_trades_v3_net.csv` | v3 trade log (net 0.25% commission) |

### `MD FILES/` subfolder

| File | Purpose |
|------|---------|
| `trading_project.md` | Core project reference (this document) |
| `backtest_results.md` | Backtest results (baseline, v2, v3, v3 net) |
| `kullanim_kilavuzu_v3.md` | Turkish user manual for v3 |
| `on_degerlendirme_ENT.md` | v3 pre-integration review |
| `on_degerlendirme_ST3.md` | v3 pre-implementation quantitative review |
| `proje_durum.md` | Old project status (archived) |
| `proje_durum-eski.md` | Old project status (archived) |

### Cleanup Summary

1. **Backtest artifacts** (`backtest_v3.py`, `backtest_v3_net.py`, `baseline_backtest*.py`, `baseline_trades*.csv`) → moved to `BACKTEST_FILES/`
2. **Old status reports** (`proje_durum.md`, `proje_durum-eski.md`) → moved to `MD FILES/`
3. **`.clineignore`** updated to ignore `BACKTEST_FILES/` and `proje_durum*.md`
4. **`Uyari_Baslat.bat`** fixed: path corrected from `D:\trading\fibabanka` to `D:\2- clime-uygulamalari\fibabanka`
5. **No `.md` files remain in root directory**
6. **No live imports broken** — `analiz.py`, `aday.py`, `uyari.py`, `app.py` do not import from moved backtest scripts
