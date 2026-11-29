# darwin-calendar Development Guide

[简体中文](https://github.com/darwinalpha/darwin-calendar/blob/main/docs/development-guide.cn.md)

## 1. Scope

`darwin-calendar` extracts the trading-calendar and date helpers that were
embedded in `darwin-fetch/src/darwin_fetch/utils/dates.py` (819 lines). The
extraction is deliberate, not a wholesale copy: the original file mixes three
responsibilities that belong in different layers.

| Category | Functions | In this library? |
| --- | --- | --- |
| Trading-day queries | `is_trading_day`, `previous_sessions`, `sessions_in_range`, `next_session`, `get_last_trading_day` | Yes, renamed to `trading_day(s)` |
| Pure date helpers | `normalize_date`, `compact_date`, `parse_flexible_date`, `date_to_millis_*`, `chunk_*_range` | Yes |
| CLI parameter helpers | `normalize_dates_in_params`, `compact_dates_in_params`, `ensure_year_month_in_params`, `validate_date_params_mutually_exclusive` | No — they depend on CLI action objects (`from_source`, `ActionError`) and belong to the consuming application |

---

## 2. Key decisions

### 2.1 No static calendar CSV

The legacy code shipped `stock_calendar.csv` (13,163 rows) to cover sessions
before 2006. A key detail: `get_calendar("XSHG")` by default starts at
`2006-11-29`, which would silently drop that history. Passing an explicit
`start="1990-12-19"` extends XSHG (and XHKG/XNYS/XKRX) over the entire legacy
CSV range; XTKS is the sole exception with a `1997-01-01` floor. The library
therefore sets `CALENDAR_START` per calendar in `get_calendar`, and no CSV is
shipped. Shipping the CSV would duplicate library data and create a second
source of truth.

### 2.2 `sessions` renamed to `trading_days`

`exchange_calendars` uses "session" as a domain term. The public API of this
library uses "trading day(s)" to match the vocabulary of Darwin data tools:

| Legacy | This library |
| --- | --- |
| `previous_sessions` | `previous_trading_days` |
| `sessions_in_range` | `trading_days_in_range` |
| `next_session` | `next_trading_day` |

The `ExchangeCalendar` object returned by `get_calendar` still exposes its
native `sessions` attributes; this is a deliberate boundary — the wrapper API
is normalized, the delegated object is not.

### 2.3 `cutoff_hours` is a parameter, not a constant

`get_last_trading_day` encodes a data-readiness policy: today's data counts as
available only after session close plus N hours. The legacy default was 3.0.
This value is domain policy, not calendar data, so it is an explicit argument
with a default rather than a hard-coded rule. `now` is also injectable so the
boundary can be tested deterministically without clock mocking.

### 2.4 Exchange mapping is domain-oriented

`SSE` and `SZSE` both map to `XSHG`; `NASDAQ`, `NYSE` and `AMEX` map to `XNYS`.
This mirrors the legacy mapping and keeps callers free of calendar-library
naming. Each domain label gets its own cache entry, so the same underlying
calendar object is reused without conflating labels.

### 2.5 Legacy return shapes preserved

`previous_trading_days`, `trading_days_in_range` and `next_trading_day` return
compact `YYYYMMDD` strings, and `trading_days_in_range` returns newest first,
matching the legacy functions. `chunk_months_range` keeps the four-tuple
`(start, end, start_ms, end_ms)` contract used by the tickflow adapter. These
choices let a later `darwin-fetch` migration replace imports without rewriting
call sites.

---

## 3. Behavior notes

- `previous_trading_days` uses a left insertion point into `sessions`, which
  gives an exact "strictly before" bound for both session and non-session
  reference dates. `date_to_session(direction="previous")` was rejected
  because it returns the reference day itself when it is a session.
- `trading_days_in_range` clamps to `[first_session, last_session]` before
  calling `sessions_in_range`, because the underlying method indexes into
  `sessions` and future dates would otherwise raise.
- `next_trading_day` uses a right insertion point so the reference day is
  skipped even when it is itself a session.
- `get_last_trading_day` interprets naive `now` values as UTC+8, matching the
  timezone used by the legacy implementation on its production hosts.
- Millisecond boundaries use UTC+8. A full day spans 86,399,999 ms
  (00:00:00.000 to 23:59:59.999 inclusive).
- `chunk_months_range` reproduces the legacy month arithmetic: advance N
  months from the reference date and subtract one day. The 12-month case is
  aligned to calendar years.

---

## 4. Testing

- `tests/unit` uses a deterministic `FakeCalendar` for `core.py` behavior. No
  installed calendar data is required for these tests.
- `tests/integration` uses the real `exchange_calendars` data bundled in the
  wheel. It is offline; no network access is needed.
- `tests/contract` checks the exported API, docstrings, and UTF-8/LF encoding
  of all source and Markdown files.

Run:

```bash
uv venv --python 3.12
uv pip install -e ".[test]"
uv run pytest
```
