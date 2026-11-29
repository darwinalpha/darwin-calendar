"""Contract tests: public API, signatures and source-file conventions."""

import inspect
from pathlib import Path

import darwin_calendar as dc

ROOT = Path(__file__).resolve().parents[2]


def test_public_api_names_are_exported():
    expected = {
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
    }
    assert expected <= set(dc.__all__)
    for name in expected:
        assert callable(getattr(dc, name)), name


def test_sessions_naming_is_not_exposed():
    # The public surface uses ``trading_day(s)`` consistently.
    assert not any("session" in name for name in dc.__all__)


def test_public_functions_have_docstrings():
    for name in dc.__all__:
        obj = getattr(dc, name)
        if inspect.isfunction(obj) or inspect.isclass(obj):
            assert obj.__doc__, f"{name} lacks a docstring"


def test_source_files_are_utf8_and_lf():
    sources = list((ROOT / "src").rglob("*.py")) + list((ROOT / "tests").rglob("*.py"))
    assert sources
    for path in sources:
        raw = path.read_bytes()
        raw.decode("utf-8")
        assert b"\r\n" not in raw, f"CRLF found in {path}"


def test_markdown_files_are_utf8_and_lf():
    docs = list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md"))
    assert docs
    for path in docs:
        raw = path.read_bytes()
        raw.decode("utf-8")
        assert b"\r\n" not in raw, f"CRLF found in {path}"
