from __future__ import annotations

from datetime import date

import pytest

from app.intelligence.ats_engine import _extract_experience_years


def test_extract_experience_years_handles_short_month_range() -> None:
    years = _extract_experience_years(
        "",
        resume_experience=[{"duration": "Jan 2025 - Feb 2025"}],
        as_of=date(2025, 7, 1),
    )
    assert years == pytest.approx(2 / 12, abs=0.02)


def test_extract_experience_years_handles_six_month_range() -> None:
    years = _extract_experience_years(
        "",
        resume_experience=[{"duration": "Feb 2025 - Jul 2025"}],
        as_of=date(2025, 7, 1),
    )
    assert years == pytest.approx(6 / 12, abs=0.02)


def test_extract_experience_years_merges_overlap() -> None:
    years = _extract_experience_years(
        "",
        resume_experience=[
            {"duration": "Jan 2025 - Apr 2025"},
            {"duration": "Mar 2025 - Jul 2025"},
        ],
        as_of=date(2025, 7, 1),
    )
    assert years == pytest.approx(7 / 12, abs=0.02)


def test_extract_experience_years_handles_present() -> None:
    years = _extract_experience_years(
        "",
        resume_experience=[{"duration": "Aug 2023 - Present"}],
        as_of=date(2026, 4, 24),
    )
    assert years == pytest.approx(33 / 12, abs=0.05)
