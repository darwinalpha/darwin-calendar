"""Date-range expansion helpers.

These functions combine pure date parsing with the trading-day policy from
``core.py``. They are kept in a separate module so the low-level helpers remain
usable without pulling in calendar logic.

日期区间展开辅助函数。这些函数把纯日期解析与 ``core.py`` 的交易日策略组合起来。
单独成模块，使底层辅助函数在不引入日历逻辑的情况下仍可使用。
"""

from datetime import datetime
from typing import Optional, Tuple

from .constants import CST
from .core import get_last_trading_day
from .format import normalize_date

__all__ = ["get_trade_date", "parse_date_range_from_date", "parse_date_range_from_year"]


def get_trade_date(date_str: Optional[str] = None) -> str:
    """Return a user-supplied date or the latest available trading day.

    返回用户指定的日期，或最近一个数据可用的交易日。

    Args:
        date_str: Optional date, ``YYYY-MM-DD`` or ``YYYYMMDD``.

    Returns:
        Date string in ``YYYY-MM-DD`` form.
    """
    if date_str is not None:
        return normalize_date(date_str)
    return get_last_trading_day()


def parse_date_range_from_date(date_str: str) -> Tuple[str, str]:
    """Expand a single date into a one-day range.

    将单日日期展开为起止相同的区间。

    Args:
        date_str: ``YYYY-MM-DD`` or ``YYYYMMDD``.

    Returns:
        ``(start, end)`` pair in ``YYYY-MM-DD`` form.
    """
    day = normalize_date(date_str)
    return day, day


def parse_date_range_from_year(year: str) -> Tuple[str, str]:
    """Expand a year into a date range, capped at the latest trading day.

    将年份展开为日期区间；未来或当年区间的结束日截断到最近交易日。

    Args:
        year: Four-digit year string.

    Returns:
        ``(start, end)`` pair in ``YYYY-MM-DD`` form.
    """
    start_date = f"{year}-01-01"
    end_date = f"{year}-12-31"

    # Clamp only when the year has not fully elapsed; historical years keep
    # their literal Dec 31 boundary.
    today = datetime.now(CST).date()
    end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
    if end_date_obj >= today:
        end_date = get_last_trading_day()

    return start_date, end_date
