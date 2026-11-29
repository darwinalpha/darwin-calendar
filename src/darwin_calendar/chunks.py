"""Date-range chunking helpers.

Chunk boundaries are calendar-independent: they split wall-clock ranges, not
trading sessions. Return shapes match the legacy helpers so a future migration
of ``darwin-fetch`` can replace imports without rewriting call sites.

日期区间切片辅助函数。切片边界与交易日历无关：切分的是自然日区间，而非交易日。
返回结构刻意保持与旧版一致，便于后续迁移 ``darwin-fetch`` 时直接替换导入。
"""

from datetime import datetime, timedelta
from typing import List, Tuple

from dateutil.relativedelta import relativedelta

from .format import date_to_millis_end, date_to_millis_start, parse_flexible_date

__all__ = ["chunk_days_range", "chunk_months_range"]


def chunk_days_range(
    start_str: str,
    end_str: str,
    chunk_days: int,
) -> List[Tuple[str, str]]:
    """Split a range into fixed-width day chunks.

    将日期区间按固定天数切片。

    Args:
        start_str: Inclusive start, ``YYYYMMDD`` or ``YYYY-MM-DD``.
        end_str: Inclusive end, same forms.
        chunk_days: Days per chunk; must be positive.

    Returns:
        List of ``(start, end)`` pairs in ``YYYYMMDD`` form.

    Raises:
        ValueError: If the range is inverted or ``chunk_days`` is not positive.
    """
    if chunk_days < 1:
        raise ValueError(f"chunk_days 必须为正整数: {chunk_days}")

    start = parse_flexible_date(start_str)
    end = parse_flexible_date(end_str)
    if start > end:
        raise ValueError(f"start_date ({start_str}) 晚于 end_date ({end_str})")

    chunks: List[Tuple[str, str]] = []
    current = start
    while current <= end:
        chunk_end = min(current + timedelta(days=chunk_days - 1), end)
        chunks.append(
            (current.strftime("%Y%m%d"), chunk_end.strftime("%Y%m%d"))
        )
        current = chunk_end + timedelta(days=1)
    return chunks


def chunk_months_range(
    start_str: str,
    end_str: str,
    chunk_months: int,
) -> List[Tuple[str, str, int, int]]:
    """Split a range into month-aligned chunks with millisecond bounds.

    将日期区间按自然月/月数切片，并附带毫秒时间戳边界。

    ``chunk_months == 12`` aligns chunks to calendar years; other values
    advance in fixed month steps from ``start``. This matches the legacy
    ``darwin-fetch`` contract so imports can be swapped without behaviour
    changes.
    12 表示按自然年，其他值从起始日按固定月数推进。与旧版 ``darwin-fetch``
    行为一致，便于后续迁移时直接替换导入。

    Args:
        start_str: Inclusive start, ``YYYYMMDD`` or ``YYYY-MM-DD``.
        end_str: Inclusive end, same forms.
        chunk_months: Months per chunk; must be positive.

    Returns:
        List of ``(start, end, start_ms, end_ms)`` tuples. Dates are
        ``YYYYMMDD``; millisecond bounds use UTC+8.

    Raises:
        ValueError: If the range is inverted or ``chunk_months`` is not positive.
    """
    if chunk_months < 1:
        raise ValueError(f"chunk_months 必须为正整数: {chunk_months}")

    start = parse_flexible_date(start_str)
    end = parse_flexible_date(end_str)
    if start > end:
        raise ValueError(f"start_date ({start_str}) 晚于 end_date ({end_str})")

    if chunk_months == 12:
        boundaries = _year_boundaries(start, end)
    else:
        boundaries = _n_month_boundaries(start, end, chunk_months)

    return [_make_chunk(begin, finish) for begin, finish in boundaries]


def _year_boundaries(
    start: datetime, end: datetime
) -> List[Tuple[datetime, datetime]]:
    """Yield calendar-year aligned ``(start, end)`` pairs."""
    result: List[Tuple[datetime, datetime]] = []
    current = start
    while current <= end:
        year_end = datetime(current.year, 12, 31)
        chunk_end = min(year_end, end)
        result.append((current, chunk_end))
        current = chunk_end + timedelta(days=1)
    return result


def _n_month_boundaries(
    start: datetime, end: datetime, months: int
) -> List[Tuple[datetime, datetime]]:
    """Yield fixed month-step ``(start, end)`` pairs anchored at ``start``."""
    result: List[Tuple[datetime, datetime]] = []
    current = start
    while current <= end:
        chunk_end = current + relativedelta(months=months) - timedelta(days=1)
        chunk_end = min(chunk_end, end)
        result.append((current, chunk_end))
        current = chunk_end + timedelta(days=1)
    return result


def _make_chunk(start: datetime, end: datetime) -> Tuple[str, str, int, int]:
    """Build one chunk tuple with compact dates and UTC+8 millisecond bounds."""
    start_s = start.strftime("%Y%m%d")
    end_s = end.strftime("%Y%m%d")
    return (
        start_s,
        end_s,
        date_to_millis_start(start_s),
        date_to_millis_end(end_s),
    )
