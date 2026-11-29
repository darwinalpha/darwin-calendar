# darwin-calendar

[简体中文](https://github.com/darwinalpha/darwin-calendar/blob/main/README.cn.md)

Trading-day queries and date utilities for Darwin data tools, built on
`exchange_calendars` 4.13+.

- No bundled static calendar data. Calendars are instantiated with an explicit
  early `start`, extending coverage back to 1990-12-19 (XTKS: 1997-01-01),
  which supersedes the legacy CSV fallback.
- Domain-level exchange labels (`SSE`, `SZSE`, `HKEX`, `NASDAQ`, `NYSE`, `AMEX`,
  `TSE`, `KRX`) map to official calendar names; labels sharing a market share
  one cached calendar instance.
- Consistent `trading_day(s)` naming throughout the public API.
- Pure date helpers (formatting, chunking, millisecond conversion) are usable
  without calendar configuration.

```bash
pip install darwin-calendar
```

Python >= 3.12.

---

## 1. Quick start

```python
from darwin_calendar import (
    get_last_trading_day,
    is_trading_day,
    previous_trading_days,
    trading_days_in_range,
)

is_trading_day("2026-11-27", "SSE")            # True
previous_trading_days("2026-11-27", 3, "SSE")  # ['20261126', '20261125', '20261124']
trading_days_in_range("2026-11-23", "2026-11-27", "SSE")
get_last_trading_day("SSE")                    # 'YYYY-MM-DD'
```

`get_last_trading_day` treats a session as available only after its close plus
`cutoff_hours` (default `3.0`). Override the threshold explicitly, or pass a
`now` value for deterministic tests:

```python
from datetime import datetime, timezone

get_last_trading_day("SSE", cutoff_hours=4)
get_last_trading_day("SSE", now=datetime(2026, 11, 27, 8, 0, tzinfo=timezone.utc))
```

---

## 2. Public API

### Trading days (`core.py`)

| Function | Returns |
| --- | --- |
| `get_calendar(exchange="SSE")` | Cached `ExchangeCalendar` instance |
| `is_trading_day(date, exchange="SSE")` | `bool` |
| `previous_trading_days(date, n=1, exchange="SSE")` | `list[str]`, newest first, `YYYYMMDD` |
| `trading_days_in_range(start, end, exchange="SSE")` | `list[str]`, newest first, `YYYYMMDD` |
| `next_trading_day(date, exchange="SSE")` | `str`, `YYYYMMDD` |
| `get_last_trading_day(exchange="SSE", cutoff_hours=3.0, now=None)` | `str`, `YYYY-MM-DD` |

### Date formatting (`format.py`)

| Function | Returns |
| --- | --- |
| `normalize_date(value)` | `YYYY-MM-DD` |
| `compact_date(value)` | `YYYYMMDD` |
| `parse_flexible_date(value)` | naive `datetime` |
| `date_to_millis_start(value)` | UTC+8 millisecond timestamp at 00:00:00.000 |
| `date_to_millis_end(value)` | UTC+8 millisecond timestamp at 23:59:59.999 |
| `normalize_date_input(start_date, end_date, since_ts_millis, until_ts_millis)` | `(start, end)` in `YYYYMMDD` |

### Range chunking (`chunks.py`)

| Function | Returns |
| --- | --- |
| `chunk_days_range(start, end, chunk_days)` | `list[(start, end)]` in `YYYYMMDD` |
| `chunk_months_range(start, end, chunk_months)` | `list[(start, end, start_ms, end_ms)]`; `12` aligns to years, `1` to months |

### Range expansion (`ranges.py`)

| Function | Returns |
| --- | --- |
| `get_trade_date(date_str=None)` | Supplied date or latest trading day |
| `parse_date_range_from_date(date_str)` | `(start, end)` for a single day |
| `parse_date_range_from_year(year)` | `(start, end)`, capped at the latest trading day |

### Constants and exceptions

`CST`, `DEFAULT_EXCHANGE`, `DEFAULT_CUTOFF_HOURS`, `EXCHANGE_MAP`,
`DATES_SINGLE`, `DATES_RANGE`, `DATES_LIST`; `CalendarError`,
`UnknownExchangeError`.

---

## 3. Design notes

See [development guide](docs/development-guide.md) for design decisions,
including why no static CSV is shipped and which `dates.py` helpers were
intentionally left out of this library.

---

## 4. Conventions

- UTF-8 + LF everywhere; source files are checked by contract tests.
- Bilingual documentation and docstrings; public APIs are documented.
- Fast, offline unit tests with a fake calendar; real-calendar integration
  tests use bundled data and need no network.
- Typed exceptions with context; `UnknownExchangeError` remains a `ValueError`
  subclass for legacy-handler compatibility.

---

## 5. License

MIT. See [LICENSE](LICENSE).
