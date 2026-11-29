"""Trading-day queries backed by ``exchange_calendars``.

The library never ships a static calendar file. Modern ``exchange_calendars``
(4.13+) covers XSHG from 1990-12-03 onward, which supersedes the legacy CSV
fallback that existed only for older library versions.

基于 ``exchange_calendars`` 的交易日查询。本库不分发静态日历文件：新版
``exchange_calendars``（4.13+）的 XSHG 从 1990-12-03 起覆盖，已取代旧版
仅为老库版本准备的 CSV 回退。
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd
from exchange_calendars import ExchangeCalendar, get_calendar as _xcals_get_calendar

from .constants import (
    CALENDAR_START,
    CST,
    DEFAULT_CUTOFF_HOURS,
    DEFAULT_EXCHANGE,
    EXCHANGE_MAP,
)
from .exceptions import UnknownExchangeError
from .format import compact_date, normalize_date

__all__ = [
    "get_calendar",
    "get_last_trading_day",
    "is_trading_day",
    "next_trading_day",
    "previous_trading_days",
    "trading_days_in_range",
]

# Cache by domain label; ``exchange_calendars`` caches by official name, but
# mapping several labels to one official name still needs one stable handle.
_CALENDAR_CACHE: Dict[str, ExchangeCalendar] = {}


def get_calendar(exchange: str = DEFAULT_EXCHANGE) -> ExchangeCalendar:
    """Return a cached ``ExchangeCalendar`` for a Darwin exchange label.

    返回 Darwin 交易所标签对应的缓存 ``ExchangeCalendar`` 对象。

    Args:
        exchange: One of :data:`~darwin_calendar.constants.EXCHANGE_MAP`.

    Returns:
        The calendar instance, cached for the lifetime of the process.

    Raises:
        UnknownExchangeError: If the label is not registered.
    """
    label = exchange.upper()
    if label in _CALENDAR_CACHE:
        return _CALENDAR_CACHE[label]

    name = EXCHANGE_MAP.get(label)
    if name is None:
        raise UnknownExchangeError(exchange, EXCHANGE_MAP)

    # Pass an explicit start: the library default (2006-11-29) would drop the
    # pre-2006 sessions that the legacy static CSV used to supply.
    calendar = _xcals_get_calendar(name, start=CALENDAR_START[name])
    _CALENDAR_CACHE[label] = calendar
    return calendar


def _session_to_compact(session: Any) -> str:
    """Convert a pandas session timestamp to ``YYYYMMDD``."""
    return pd.Timestamp(session).strftime("%Y%m%d")


def is_trading_day(date: str, exchange: str = DEFAULT_EXCHANGE) -> bool:
    """Check whether a date is a trading session.

    判断某日是否为交易日。

    Args:
        date: ``YYYY-MM-DD`` or ``YYYYMMDD``.
        exchange: Exchange label, defaults to ``SSE``.

    Returns:
        ``True`` if the date is a session of that exchange.
    """
    calendar = get_calendar(exchange)
    return bool(calendar.is_session(normalize_date(date)))


def previous_trading_days(
    date: str,
    n: int = 1,
    exchange: str = DEFAULT_EXCHANGE,
) -> List[str]:
    """Return the ``n`` sessions strictly before ``date``, newest first.

    返回 ``date`` 之前（不含当日）的 ``n`` 个交易日，最近的在前。

    Args:
        date: Reference date, ``YYYY-MM-DD`` or ``YYYYMMDD``.
        n: Number of sessions to return.
        exchange: Exchange label, defaults to ``SSE``.

    Returns:
        Compact ``YYYYMMDD`` strings. The list is shorter than ``n`` when the
        calendar does not have enough prior sessions.

    Raises:
        ValueError: If ``n`` is negative.
    """
    if n < 0:
        raise ValueError(f"n 必须非负: {n}")
    if n == 0:
        return []

    calendar = get_calendar(exchange)
    day = pd.Timestamp(normalize_date(date))

    # ``date_to_session(previous)`` returns the day itself when it is a
    # session. A left insertion point gives an exact "strictly before" bound
    # for both session and non-session reference dates.
    index = int(calendar.sessions.searchsorted(day, side="left"))
    start = max(0, index - n)
    return [_session_to_compact(s) for s in calendar.sessions[start:index][::-1]]


def trading_days_in_range(
    start: str,
    end: str,
    exchange: str = DEFAULT_EXCHANGE,
) -> List[str]:
    """Return all sessions in ``[start, end]``, newest first.

    返回 ``[start, end]`` 区间内的全部交易日，最近的在前。

    Args:
        start: Inclusive range start, ``YYYY-MM-DD`` or ``YYYYMMDD``.
        end: Inclusive range end, same forms.
        exchange: Exchange label, defaults to ``SSE``.

    Returns:
        Compact ``YYYYMMDD`` strings in descending order.
    """
    calendar = get_calendar(exchange)
    first = pd.Timestamp(normalize_date(start))
    last = pd.Timestamp(normalize_date(end))

    if first > last:
        return []

    # Clamp to the calendar's covered range; ``sessions_in_range`` indexes into
    # ``sessions`` and would otherwise return empty or raise for future dates.
    first = max(first, calendar.first_session)
    last = min(last, calendar.last_session)
    if first > last:
        return []

    sessions = calendar.sessions_in_range(first, last)
    return [_session_to_compact(s) for s in sessions[::-1]]


def next_trading_day(date: str, exchange: str = DEFAULT_EXCHANGE) -> str:
    """Return the first session strictly after ``date``.

    返回 ``date`` 之后（不含当日）的第一个交易日。

    Args:
        date: Reference date, ``YYYY-MM-DD`` or ``YYYYMMDD``.
        exchange: Exchange label, defaults to ``SSE``.

    Returns:
        Compact ``YYYYMMDD`` string.

    Raises:
        ValueError: If the date is at or beyond the calendar's last session.
    """
    calendar = get_calendar(exchange)
    day = pd.Timestamp(normalize_date(date))
    # A right insertion point skips the reference day even when it is a
    # session, matching the "strictly after" contract.
    index = int(calendar.sessions.searchsorted(day, side="right"))
    if index >= len(calendar.sessions):
        raise ValueError(f"日期超出日历范围: {date}")
    return _session_to_compact(calendar.sessions[index])


def get_last_trading_day(
    exchange: str = DEFAULT_EXCHANGE,
    cutoff_hours: float = DEFAULT_CUTOFF_HOURS,
    now: Optional[datetime] = None,
) -> str:
    """Return the latest session whose data is considered available.

    返回当前时刻下数据可用的最近交易日。

    A session counts as available only after its close plus ``cutoff_hours``;
    before that boundary the previous session is returned. This is a data
    readiness policy, exposed as a parameter rather than hard-coded so callers
    can choose a different threshold.

    只有当交易日收盘时间加上 ``cutoff_hours`` 之后，当日数据才算可用；
    在此之前返回上一个交易日。这是数据就绪策略，作为参数暴露而非硬编码，
    调用方可自行选择阈值。

    Args:
        exchange: Exchange label, defaults to ``SSE``.
        cutoff_hours: Hours after session close before data is deemed ready.
        now: Injectable reference time for deterministic tests. Naive values
            are interpreted in UTC+8; timezone-aware values are converted to
            UTC+8 for the local-date decision.

    Returns:
        Date string in ``YYYY-MM-DD`` form.
    """
    calendar = get_calendar(exchange)

    reference = pd.Timestamp.now(tz="UTC") if now is None else pd.Timestamp(now)
    if reference.tzinfo is None:
        reference = reference.tz_localize(CST)
    reference = reference.tz_convert(CST)
    local_date = reference.strftime("%Y-%m-%d")
    day = pd.Timestamp(local_date)

    if day < calendar.first_session:
        raise ValueError(f"日期超出日历范围: {local_date}")

    if day > calendar.last_session:
        day = calendar.last_session

    if calendar.is_session(day):
        close = pd.Timestamp(calendar.session_close(day)).tz_convert(CST)
        if reference >= close + pd.Timedelta(hours=cutoff_hours):
            return local_date
        session = calendar.previous_session(day)
    else:
        session = calendar.date_to_session(day, direction="previous")

    return pd.Timestamp(session).strftime("%Y-%m-%d")
