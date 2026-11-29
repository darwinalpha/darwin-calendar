"""Typed exceptions raised by this library.

Exceptions carry enough context for callers to log and act on them without
parsing messages. They subclass ``ValueError`` where the legacy code did, so
existing ``except ValueError`` handlers keep working after migration.

本库的类型化异常。异常携带足够上下文，调用方无需解析消息即可记录和处理。
在旧代码使用 ``ValueError`` 的地方保持继承关系，使迁移后的
``except ValueError`` 处理器继续有效。
"""

from typing import Any

__all__ = ["CalendarError", "UnknownExchangeError"]


class CalendarError(ValueError):
    """Base error for this library."""


class UnknownExchangeError(CalendarError):
    """Raised when an exchange label has no registered calendar.

    Attributes:
        exchange: The label that was requested.
        supported: Sorted list of accepted labels, for actionable error messages.
    """

    def __init__(self, exchange: str, supported: Any) -> None:
        self.exchange = exchange
        self.supported = sorted(supported)
        super().__init__(
            f"未知交易所: {exchange}，支持: {', '.join(self.supported)}"
        )
