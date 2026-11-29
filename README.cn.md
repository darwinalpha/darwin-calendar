# darwin-calendar

[English](https://github.com/darwinalpha/darwin-calendar/blob/main/README.md)

基于 `exchange_calendars` 4.13+ 的交易日查询与日期工具库。

- **不分发静态日历数据**。日历实例化时显式指定较早的 `start`，覆盖至 1990-12-19（XTKS 为 1997-01-01），已取代旧版 CSV 回退。
- 业务层交易所标签（`SSE`、`SZSE`、`HKEX`、`NASDAQ`、`NYSE`、`AMEX`、`TSE`、`KRX`）映射到官方日历名；共享市场的标签共用同一缓存实例。
- 公开 API 统一使用 `trading_day(s)` 命名。
- 纯日期辅助函数（格式化、切片、毫秒转换）无需日历配置即可使用。

```bash
pip install darwin-calendar
```

Python >= 3.12。

---

## 1. 快速开始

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

`get_last_trading_day` 只在交易日收盘加 `cutoff_hours`（默认 `3.0`）之后才认为当日数据可用。可显式覆盖阈值，或传入 `now` 使测试可确定：

```python
from datetime import datetime, timezone

get_last_trading_day("SSE", cutoff_hours=4)
get_last_trading_day("SSE", now=datetime(2026, 11, 27, 8, 0, tzinfo=timezone.utc))
```

---

## 2. 公开 API

### 交易日（`core.py`）

| 函数 | 返回值 |
| --- | --- |
| `get_calendar(exchange="SSE")` | 缓存的 `ExchangeCalendar` 实例 |
| `is_trading_day(date, exchange="SSE")` | `bool` |
| `previous_trading_days(date, n=1, exchange="SSE")` | `list[str]`，最近在前，`YYYYMMDD` |
| `trading_days_in_range(start, end, exchange="SSE")` | `list[str]`，最近在前，`YYYYMMDD` |
| `next_trading_day(date, exchange="SSE")` | `str`，`YYYYMMDD` |
| `get_last_trading_day(exchange="SSE", cutoff_hours=3.0, now=None)` | `str`，`YYYY-MM-DD` |

### 日期格式化（`format.py`）

| 函数 | 返回值 |
| --- | --- |
| `normalize_date(value)` | `YYYY-MM-DD` |
| `compact_date(value)` | `YYYYMMDD` |
| `parse_flexible_date(value)` | 无时区 `datetime` |
| `date_to_millis_start(value)` | UTC+8 当日 00:00:00.000 毫秒时间戳 |
| `date_to_millis_end(value)` | UTC+8 当日 23:59:59.999 毫秒时间戳 |
| `normalize_date_input(start_date, end_date, since_ts_millis, until_ts_millis)` | `(start, end)`，`YYYYMMDD` |

### 区间切片（`chunks.py`）

| 函数 | 返回值 |
| --- | --- |
| `chunk_days_range(start, end, chunk_days)` | `list[(start, end)]`，`YYYYMMDD` |
| `chunk_months_range(start, end, chunk_months)` | `list[(start, end, start_ms, end_ms)]`；`12` 按自然年，`1` 按自然月 |

### 区间展开（`ranges.py`）

| 函数 | 返回值 |
| --- | --- |
| `get_trade_date(date_str=None)` | 指定日期或最近交易日 |
| `parse_date_range_from_date(date_str)` | 单日的 `(start, end)` |
| `parse_date_range_from_year(year)` | `(start, end)`，结束日截断到最近交易日 |

### 常量与异常

`CST`、`DEFAULT_EXCHANGE`、`DEFAULT_CUTOFF_HOURS`、`EXCHANGE_MAP`、
`DATES_SINGLE`、`DATES_RANGE`、`DATES_LIST`；`CalendarError`、`UnknownExchangeError`。

---

## 3. 设计说明

设计决策见[开发指南](docs/development-guide.cn.md)，包括为何不分发静态 CSV，
以及 `dates.py` 中哪些辅助函数刻意未纳入本库。

---

## 4. 规范

- 全程 UTF-8 + LF；契约测试校验源文件编码。
- 双语文档与 docstring；公开 API 均有说明。
- 单元测试用 fake 日历，快速且离线；集成测试使用随包数据，无需联网。
- 带上下文的类型化异常；`UnknownExchangeError` 保持 `ValueError` 子类，兼容旧版处理器。

---

## 5. 许可

MIT。见 [LICENSE](LICENSE)。
