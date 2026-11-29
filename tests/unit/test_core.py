"""Unit tests for trading-day queries using a deterministic fake calendar."""

from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest

from darwin_calendar import core
from darwin_calendar.constants import CST
from darwin_calendar.exceptions import UnknownExchangeError


class FakeCalendar:
    """Minimal stand-in implementing only the methods ``core`` consumes."""

    def __init__(self, sessions):
        self.sessions = pd.DatetimeIndex([pd.Timestamp(d) for d in sessions])
        self.first_session = self.sessions[0]
        self.last_session = self.sessions[-1]

    def is_session(self, date):
        return pd.Timestamp(date) in self.sessions

    def date_to_session(self, date, direction="none"):
        day = pd.Timestamp(date)
        if self.is_session(day):
            return day
        if direction == "previous":
            prior = self.sessions[self.sessions < day]
            if len(prior) == 0:
                raise ValueError("no prior session")
            return prior[-1]
        if direction == "next":
            following = self.sessions[self.sessions > day]
            if len(following) == 0:
                raise ValueError("no following session")
            return following[0]
        raise ValueError("not a session")

    def sessions_in_range(self, start, end):
        mask = (self.sessions >= pd.Timestamp(start)) & (
            self.sessions <= pd.Timestamp(end)
        )
        return self.sessions[mask]

    def previous_session(self, session):
        prior = self.sessions[self.sessions < pd.Timestamp(session)]
        return prior[-1]

    def session_close(self, session):
        return pd.Timestamp(session).tz_localize(CST).replace(hour=15, minute=0)


@pytest.fixture
def fake_calendar(monkeypatch):
    calendar = FakeCalendar(
        [
            "2026-11-23",
            "2026-11-24",
            "2026-11-25",
            "2026-11-26",
            "2026-11-27",
            "2026-11-30",
        ]
    )
    monkeypatch.setattr(core, "get_calendar", lambda exchange="SSE": calendar)
    return calendar


def test_is_trading_day(fake_calendar):
    assert core.is_trading_day("2026-11-27")
    assert not core.is_trading_day("2026-11-28")


def test_previous_trading_days_newest_first(fake_calendar):
    assert core.previous_trading_days("2026-11-27", 3) == [
        "20261126",
        "20261125",
        "20261124",
    ]


def test_previous_trading_days_from_non_session(fake_calendar):
    assert core.previous_trading_days("2026-11-28", 2) == [
        "20261127",
        "20261126",
    ]


def test_previous_trading_days_clamps_to_first_session(fake_calendar):
    assert core.previous_trading_days("1990-01-01", 3) == []


def test_previous_trading_days_zero_and_negative(fake_calendar):
    assert core.previous_trading_days("2026-11-27", 0) == []
    with pytest.raises(ValueError):
        core.previous_trading_days("2026-11-27", -1)


def test_trading_days_in_range_is_inclusive_and_descending(fake_calendar):
    assert core.trading_days_in_range("2026-11-24", "2026-11-27") == [
        "20261127",
        "20261126",
        "20261125",
        "20261124",
    ]


def test_trading_days_in_range_clamps_beyond_last_session(fake_calendar):
    assert core.trading_days_in_range("2026-11-30", "2027-01-01") == ["20261130"]


def test_trading_days_in_range_inverted_returns_empty(fake_calendar):
    assert core.trading_days_in_range("2026-11-27", "2026-11-24") == []


def test_next_trading_day(fake_calendar):
    assert core.next_trading_day("2026-11-26") == "20261127"
    assert core.next_trading_day("2026-11-28") == "20261130"


def test_next_trading_day_beyond_last_session(fake_calendar):
    with pytest.raises(ValueError):
        core.next_trading_day("2026-12-01")


def test_get_last_trading_day_before_cutoff(fake_calendar):
    # 2026-11-27 15:00 CST, default cutoff 3h -> previous session.
    now = datetime(2026, 11, 27, 7, 0, tzinfo=timezone.utc)
    assert core.get_last_trading_day(now=now) == "2026-11-26"


def test_get_last_trading_day_after_cutoff(fake_calendar):
    # 19:00 CST = 15:00 close + 3h cutoff.
    now = datetime(2026, 11, 27, 11, 0, tzinfo=timezone.utc)
    assert core.get_last_trading_day(now=now) == "2026-11-27"


def test_get_last_trading_day_cutoff_is_configurable(fake_calendar):
    now = datetime(2026, 11, 27, 10, 30, tzinfo=timezone.utc)
    assert core.get_last_trading_day(now=now, cutoff_hours=4) == "2026-11-26"


def test_get_last_trading_day_on_non_session(fake_calendar):
    now = datetime(2026, 11, 28, 8, 0, tzinfo=timezone.utc)
    assert core.get_last_trading_day(now=now) == "2026-11-27"


def test_get_last_trading_day_accepts_naive_now_as_cst(fake_calendar):
    now = datetime(2026, 11, 27, 19, 0)
    assert core.get_last_trading_day(now=now) == "2026-11-27"


def test_get_calendar_unknown_exchange():
    with pytest.raises(UnknownExchangeError) as exc:
        core.get_calendar("NOPE")
    assert exc.value.exchange == "NOPE"
    assert "SSE" in exc.value.supported


def test_get_calendar_is_cached_by_label():
    first = core.get_calendar("SSE")
    second = core.get_calendar("SSE")
    assert first is second


def test_get_calendar_maps_multiple_labels_to_one_instance():
    # SSE and SZSE share XSHG, but are cached under their own labels.
    sse = core.get_calendar("SSE")
    szse = core.get_calendar("SZSE")
    assert sse.name == szse.name == "XSHG"
