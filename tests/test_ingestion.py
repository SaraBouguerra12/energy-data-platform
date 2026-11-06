import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ingestion"))

from eco2mix_pipeline import month_ranges


def test_month_ranges_handles_leap_year_and_december():
    ranges = list(month_ranges("2024-02", "2024-03"))
    assert ranges[0] == ("2024-02-01", "2024-02-29")
    assert ranges[1] == ("2024-03-01", "2024-03-31")
    assert list(month_ranges("2023-12", "2023-12")) == [("2023-12-01", "2023-12-31")]


def test_month_ranges_crosses_year_boundary():
    ranges = list(month_ranges("2023-11", "2024-01"))
    assert [r[0] for r in ranges] == ["2023-11-01", "2023-12-01", "2024-01-01"]
    assert all(date.fromisoformat(a) <= date.fromisoformat(b) for a, b in ranges)
