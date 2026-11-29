"""Shared constants: timezone, exchange mapping and date-parameter groups.

Exchange names map the short labels used across Darwin projects to the official
``exchange_calendars`` names. Several labels share one calendar on purpose
(SSE/SZSE trade the same sessions; NASDAQ/NYSE/AMEX likewise), so callers can
keep using domain-level labels without knowing the library's naming scheme.

共享常量：时区、交易所映射与日期参数分组。交易所短名映射到
``exchange_calendars`` 的官方名称；多个标签刻意共用同一日历（沪深交易日一致，
美股三家交易所一致），调用方因此可以继续使用业务层标签。
"""

from datetime import timedelta, timezone

__all__ = [
    "CALENDAR_START",
    "CST",
    "DATES_LIST",
    "DATES_RANGE",
    "DATES_SINGLE",
    "DEFAULT_CUTOFF_HOURS",
    "DEFAULT_EXCHANGE",
    "EXCHANGE_MAP",
]

#: China Standard Time (UTC+8), used for compact-date millisecond boundaries.
CST = timezone(timedelta(hours=8))

#: Default label passed to calendar APIs.
DEFAULT_EXCHANGE = "SSE"

#: Hours after the session close at which today's data is considered ready.
#: A policy value, kept here so callers can override it explicitly.
DEFAULT_CUTOFF_HOURS = 3.0

#: Domain label -> exchange_calendars calendar name.
EXCHANGE_MAP = {
    "SSE": "XSHG",
    "SZSE": "XSHG",
    "HKEX": "XHKG",
    "NASDAQ": "XNYS",
    "NYSE": "XNYS",
    "AMEX": "XNYS",
    "TSE": "XTKS",
    "KRX": "XKRX",
}

#: Earliest start accepted by each calendar. ``exchange_calendars`` defaults to
#: 2006-11-29, which would silently drop the pre-2006 history the legacy CSV
#: used to provide. Requesting the earliest supported start avoids that; XTKS
#: is the sole exception with a 1997 floor.
#: 各日历支持的最早起始日。exchange_calendars 默认从 2006-11-29 开始，会静默
#: 丢弃旧版 CSV 覆盖的历史区间；显式请求最早可用起始日可避免该问题（XTKS 最早 1997）。
CALENDAR_START = {
    "XSHG": "1990-12-19",
    "XHKG": "1990-12-19",
    "XNYS": "1990-12-19",
    "XTKS": "1997-01-01",
    "XKRX": "1990-12-19",
}

#: Date parameters consumed by the legacy template renderer.
DATES_SINGLE = ["date", "year", "month"]
DATES_RANGE = ["start_date", "end_date"]
DATES_LIST = DATES_SINGLE + DATES_RANGE
