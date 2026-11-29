"""Unit tests for pure date-formatting helpers."""

from datetime import datetime, timezone

import pytest

from darwin_calendar import (
    compact_date,
    date_to_millis_end,
    date_to_millis_start,
    normalize_date,
    normalize_date_input,
    parse_flexible_date,
)
from darwin_calendar.constants import CST


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2026-11-27", "2026-11-27"),
        ("20261127", "2026-11-27"),
        (" 2026-11-27 ", "2026-11-27"),
    ],
)
def test_normalize_date_accepts_supported_forms(value, expected):
    assert normalize_date(value) == expected


@pytest.mark.parametrize("value", ["", "2026/11/27", "2026-1-7", "abcdefgh", "2026-13-45"])
def test_normalize_date_rejects_unsupported_forms(value):
    with pytest.raises(ValueError):
        normalize_date(value)


def test_compact_date_handles_both_input_forms():
    assert compact_date("2026-11-27") == "20261127"
    assert compact_date("20261127") == "20261127"


def test_parse_flexible_date_returns_naive_midnight():
    result = parse_flexible_date("2026-11-27")
    assert result == datetime(2026, 11, 27)


def test_millisecond_bounds_are_utc8_and_cover_full_day():
    start = date_to_millis_start("2026-11-27")
    end = date_to_millis_end("2026-11-27")
    # 23:59:59.999 UTC+8, inclusive of the final millisecond.
    assert end - start == 86_399_999
    assert datetime.fromtimestamp(start / 1000, CST).hour == 0
    assert datetime.fromtimestamp(end / 1000, CST).hour == 23


def test_millisecond_helpers_accept_compact_and_dashed_dates():
    assert date_to_millis_start("20261127") == date_to_millis_start("2026-11-27")


def test_normalize_date_input_prefers_strings():
    assert normalize_date_input("2026-11-27", "2026-11-28") == (
        "20261127",
        "20261128",
    )


def test_normalize_date_input_from_timestamps():
    start = date_to_millis_start("2026-11-27")
    end = date_to_millis_end("2026-11-27")
    assert normalize_date_input(since_ts_millis=start, until_ts_millis=end) == (
        "20261127",
        "20261127",
    )


def test_normalize_date_input_requires_a_complete_pair():
    with pytest.raises(ValueError):
        normalize_date_input(start_date="2026-11-27")


def test_millisecond_conversion_is_timezone_independent():
    # A POSIX timestamp is absolute; changing the host timezone cannot change it.
    expected = int(datetime(2026, 11, 26, 16, 0, tzinfo=timezone.utc).timestamp() * 1000)
    assert date_to_millis_start("2026-11-27") == expected
