"""Date parsing, formatting and millisecond conversion (pure functions).

These helpers have no calendar dependency. They are intentionally separate from
``core.py`` so callers that only need string normalization do not pay for
``exchange_calendars`` import time.

日期解析、格式化与毫秒时间戳转换（纯函数）。这些辅助函数不依赖交易日历，
刻意与 ``core.py`` 分离，使只需要字符串规范化的调用方无需承担
``exchange_calendars`` 的导入开销。
"""

from datetime import datetime
from typing import Optional, Tuple

from .constants import CST

__all__ = [
    "compact_date",
    "date_to_millis_end",
    "date_to_millis_start",
    "normalize_date",
    "normalize_date_input",
    "parse_flexible_date",
]


def normalize_date(date_str: str) -> str:
    """Normalize a date string to ``YYYY-MM-DD``.

    Accepted forms are ``YYYY-MM-DD`` and ``YYYYMMDD``. Whitespace is stripped;
    anything else raises ``ValueError`` rather than being silently passed
    through, so invalid input cannot reach a calendar lookup.

    将日期字符串规范化为 ``YYYY-MM-DD``。接受 ``YYYY-MM-DD`` 与 ``YYYYMMDD``
    两种形式。去除首尾空白；其他形式直接抛出 ``ValueError``，避免无效输入
    静默流入日历查询。

    Args:
        date_str: Date string in one of the two accepted forms.

    Returns:
        Date string in ``YYYY-MM-DD`` form.

    Raises:
        ValueError: If the input is empty or in an unsupported form.
    """
    if not date_str:
        raise ValueError("日期字符串为空")

    value = str(date_str).strip()

    if len(value) == 10 and value[4] == "-" and value[7] == "-":
        normalized = value
    elif len(value) == 8 and value.isdigit():
        normalized = f"{value[:4]}-{value[4:6]}-{value[6:8]}"
    else:
        raise ValueError(f"无法解析日期: {date_str}")

    # Reject impossible dates such as 2026-13-45 instead of letting them
    # surface later as an opaque pandas parse error.
    try:
        datetime.strptime(normalized, "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"无法解析日期: {date_str}") from None
    return normalized


def compact_date(date_str: str) -> str:
    """Convert a date string to ``YYYYMMDD``.

    将日期字符串转换为 ``YYYYMMDD``。

    Args:
        date_str: ``YYYY-MM-DD`` or ``YYYYMMDD``.

    Returns:
        Compact ``YYYYMMDD`` form.
    """
    return normalize_date(date_str).replace("-", "")


def parse_flexible_date(value: str) -> datetime:
    """Parse ``YYYYMMDD`` or ``YYYY-MM-DD`` into a naive ``datetime``.

    解析 ``YYYYMMDD`` 或 ``YYYY-MM-DD`` 为无时区的 ``datetime``。

    Args:
        value: Date string in either accepted form.

    Returns:
        Naive ``datetime`` at midnight.

    Raises:
        ValueError: If the input cannot be parsed.
    """
    text = str(value).strip().replace("-", "")
    if len(text) != 8 or not text.isdigit():
        raise ValueError(f"无法解析日期: {value}")
    return datetime.strptime(text, "%Y%m%d")


def date_to_millis_start(date_c: str) -> int:
    """Return the UTC+8 millisecond timestamp at 00:00:00.000 of a day.

    返回某日（UTC+8）00:00:00.000 的毫秒时间戳。

    Args:
        date_c: ``YYYYMMDD`` or ``YYYY-MM-DD``.
    """
    day = compact_date(date_c)
    dt = datetime.strptime(day, "%Y%m%d").replace(tzinfo=CST)
    return int(dt.timestamp() * 1000)


def date_to_millis_end(date_c: str) -> int:
    """Return the UTC+8 millisecond timestamp at 23:59:59.999 of a day.

    返回某日（UTC+8）23:59:59.999 的毫秒时间戳。

    Args:
        date_c: ``YYYYMMDD`` or ``YYYY-MM-DD``.
    """
    day = compact_date(date_c)
    dt = datetime.strptime(day, "%Y%m%d").replace(
        hour=23, minute=59, second=59, microsecond=999000, tzinfo=CST
    )
    return int(dt.timestamp() * 1000)


def normalize_date_input(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    since_ts_millis: Optional[int] = None,
    until_ts_millis: Optional[int] = None,
) -> Tuple[str, str]:
    """Resolve a date range from either strings or millisecond timestamps.

    String inputs take precedence. Timestamp inputs are interpreted in UTC+8,
    matching ``date_to_millis_start`` / ``date_to_millis_end``.

    从字符串或毫秒时间戳中解析日期区间。字符串输入优先；时间戳按 UTC+8
    解释，与 ``date_to_millis_start`` / ``date_to_millis_end`` 保持一致。

    Args:
        start_date: Range start, ``YYYYMMDD`` or ``YYYY-MM-DD``.
        end_date: Range end, same forms.
        since_ts_millis: Start timestamp in milliseconds (UTC+8).
        until_ts_millis: End timestamp in milliseconds (UTC+8).

    Returns:
        ``(start, end)`` pair in ``YYYYMMDD`` form.

    Raises:
        ValueError: If neither a complete string pair nor a full timestamp
            pair is supplied.
    """
    if start_date and end_date:
        return compact_date(start_date), compact_date(end_date)

    if since_ts_millis is not None and until_ts_millis is not None:
        start_dt = datetime.fromtimestamp(int(since_ts_millis) / 1000, CST)
        end_dt = datetime.fromtimestamp(int(until_ts_millis) / 1000, CST)
        return start_dt.strftime("%Y%m%d"), end_dt.strftime("%Y%m%d")

    raise ValueError(
        "无法归一化日期: "
        f"start_date={start_date}, end_date={end_date}, "
        f"since_ts_millis={since_ts_millis}, until_ts_millis={until_ts_millis}"
    )
