"""darwin-calendar: trading-day queries and date utilities.

Built on ``exchange_calendars`` 4.13+. No static calendar data is shipped:
modern library versions cover XSHG from 1990-12-03 onward.

基于 ``exchange_calendars`` 4.13+ 的交易日查询与日期工具。本库不分发静态
日历数据：新版库已覆盖 XSHG 自 1990-12-03 起的交易日。
"""

from .constants import (
    CST,
    DATES_LIST,
    DATES_RANGE,
    DATES_SINGLE,
    DEFAULT_CUTOFF_HOURS,
    DEFAULT_EXCHANGE,
    EXCHANGE_MAP,
)
from .exceptions import CalendarError, UnknownExchangeError

__version__ = "0.1.0"

__all__ = [
    "CST",
    "DATES_LIST",
    "DATES_RANGE",
    "DATES_SINGLE",
    "DEFAULT_CUTOFF_HOURS",
    "DEFAULT_EXCHANGE",
    "EXCHANGE_MAP",
    "CalendarError",
    "UnknownExchangeError",
    "__version__",
]
# Submodule symbols are re-exported below via explicit imports to keep the
# public surface discoverable without wildcard imports.
from .chunks import chunk_days_range, chunk_months_range  # noqa: E402
from .core import (  # noqa: E402
    get_calendar,
    get_last_trading_day,
    is_trading_day,
    next_trading_day,
    previous_trading_days,
    trading_days_in_range,
)
from .format import (  # noqa: E402
    compact_date,
    date_to_millis_end,
    date_to_millis_start,
    normalize_date,
    normalize_date_input,
    parse_flexible_date,
)
from .ranges import (  # noqa: E402
    get_trade_date,
    parse_date_range_from_date,
    parse_date_range_from_year,
)

__all__ += [
    "chunk_days_range",
    "chunk_months_range",
    "compact_date",
    "date_to_millis_end",
    "date_to_millis_start",
    "get_calendar",
    "get_last_trading_day",
    "get_trade_date",
    "is_trading_day",
    "next_trading_day",
    "normalize_date",
    "normalize_date_input",
    "parse_date_range_from_date",
    "parse_date_range_from_year",
    "parse_flexible_date",
    "previous_trading_days",
    "trading_days_in_range",
]
