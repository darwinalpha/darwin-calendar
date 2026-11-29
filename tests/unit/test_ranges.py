"""Unit tests for date-range expansion helpers."""

from datetime import datetime

import pytest

from darwin_calendar import ranges
from darwin_calendar.constants import CST


def test_get_trade_date_returns_normalized_input():
    assert ranges.get_trade_date("20261127") == "2026-11-27"


def test_get_trade_date_delegates_to_last_trading_day(monkeypatch):
    monkeypatch.setattr(ranges, "get_last_trading_day", lambda: "2026-11-26")
    assert ranges.get_trade_date() == "2026-11-26"


def test_parse_date_range_from_date():
    assert ranges.parse_date_range_from_date("20261127") == (
        "2026-11-27",
        "2026-11-27",
    )


def test_parse_date_range_from_past_year_uses_calendar_boundary(monkeypatch):
    monkeypatch.setattr(ranges, "get_last_trading_day", lambda: pytest.fail("not called"))
    assert ranges.parse_date_range_from_year("2020") == ("2020-01-01", "2020-12-31")


def test_parse_date_range_from_current_year_is_capped(monkeypatch):
    monkeypatch.setattr(ranges, "get_last_trading_day", lambda: "2026-11-27")

    class FrozenDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 11, 29, 12, 0, tzinfo=CST)

    monkeypatch.setattr(ranges, "datetime", FrozenDatetime)
    assert ranges.parse_date_range_from_year("2026") == (
        "2026-01-01",
        "2026-11-27",
    )
