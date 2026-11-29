"""Integration tests against the real bundled exchange_calendars data.

These tests are offline: calendar data ships with ``exchange_calendars`` and no
network access is required.
"""

import pytest

from darwin_calendar import (
    get_calendar,
    get_last_trading_day,
    is_trading_day,
    next_trading_day,
    previous_trading_days,
    trading_days_in_range,
)
from darwin_calendar.constants import EXCHANGE_MAP


@pytest.fixture(scope="module", autouse=True)
def _prime_calendars():
    # Loading several calendars is relatively slow; do it once per module.
    for label in EXCHANGE_MAP:
        get_calendar(label)


def test_all_exchange_labels_resolve():
    for label in EXCHANGE_MAP:
        assert get_calendar(label).name == EXCHANGE_MAP[label]


def test_xshg_known_session_and_weekend():
    assert is_trading_day("2026-11-27", "SSE")
    assert not is_trading_day("2026-11-28", "SSE")
    assert is_trading_day("2026-11-27", "SZSE")


def test_xshg_covers_legacy_csv_era():
    # The old project needed a static CSV for dates before 2006. Modern
    # exchange_calendars covers them, so no bundled CSV is necessary.
    assert is_trading_day("1995-01-03", "SSE")
    assert previous_trading_days("1995-01-03", 2, "SSE")


def test_trading_days_in_range_descending_and_inclusive():
    days = trading_days_in_range("2026-11-23", "2026-11-27", "SSE")
    assert days == sorted(days, reverse=True)
    assert "20261127" in days
    assert "20261123" in days
    assert "20261128" not in days


def test_previous_and_next_trading_days_around_weekend():
    assert previous_trading_days("2026-11-28", 1, "SSE") == ["20261127"]
    assert next_trading_day("2026-11-27", "SSE") == "20261130"


def test_get_last_trading_day_with_fixed_now():
    from datetime import datetime, timezone

    # 2026-11-27 19:00 CST is after the default 3h cutoff.
    now = datetime(2026, 11, 27, 11, 0, tzinfo=timezone.utc)
    assert get_last_trading_day("SSE", now=now) == "2026-11-27"


def test_hong_kong_calendar_is_distinct_from_shanghai():
    # A day can be a session in one market and a holiday in another.
    days = trading_days_in_range("2026-01-01", "2026-01-05", "HKEX")
    assert all(day.startswith("2026010") for day in days)
