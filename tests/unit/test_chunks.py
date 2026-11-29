"""Unit tests for date-range chunking."""

import pytest

from darwin_calendar import chunk_days_range, chunk_months_range
from darwin_calendar.format import date_to_millis_end, date_to_millis_start


def test_chunk_days_range_splits_full_chunks():
    assert chunk_days_range("2026-11-25", "2026-11-30", 2) == [
        ("20261125", "20261126"),
        ("20261127", "20261128"),
        ("20261129", "20261130"),
    ]


def test_chunk_days_range_truncates_last_chunk():
    assert chunk_days_range("2026-11-25", "2026-11-28", 2) == [
        ("20261125", "20261126"),
        ("20261127", "20261128"),
    ]


def test_chunk_days_range_rejects_invalid_arguments():
    with pytest.raises(ValueError):
        chunk_days_range("2026-11-30", "2026-11-25", 2)
    with pytest.raises(ValueError):
        chunk_days_range("2026-11-25", "2026-11-30", 0)


def test_chunk_months_range_calendar_months():
    chunks = chunk_months_range("2026-01-31", "2026-03-02", 1)
    # Legacy contract: advance one month from the reference date, minus a day.
    assert [(c[0], c[1]) for c in chunks] == [
        ("20260131", "20260227"),
        ("20260228", "20260302"),
    ]


def test_chunk_months_range_from_first_of_month():
    chunks = chunk_months_range("2026-01-01", "2026-02-28", 1)
    assert [(c[0], c[1]) for c in chunks] == [
        ("20260101", "20260131"),
        ("20260201", "20260228"),
    ]


def test_chunk_months_range_calendar_years():
    chunks = chunk_months_range("2025-06-01", "2027-03-01", 12)
    assert [(c[0], c[1]) for c in chunks] == [
        ("20250601", "20251231"),
        ("20260101", "20261231"),
        ("20270101", "20270301"),
    ]


def test_chunk_months_range_fixed_month_step():
    chunks = chunk_months_range("2026-01-31", "2026-07-15", 3)
    assert [(c[0], c[1]) for c in chunks] == [
        ("20260131", "20260429"),
        ("20260430", "20260715"),
    ]


def test_chunk_months_range_includes_millisecond_bounds():
    start, end, start_ms, end_ms = chunk_months_range(
        "2026-11-27", "2026-11-27", 1
    )[0]
    assert start_ms == date_to_millis_start(start)
    assert end_ms == date_to_millis_end(end)


def test_chunk_months_range_rejects_invalid_arguments():
    with pytest.raises(ValueError):
        chunk_months_range("2026-12-01", "2026-11-01", 1)
    with pytest.raises(ValueError):
        chunk_months_range("2026-11-01", "2026-11-30", 0)
