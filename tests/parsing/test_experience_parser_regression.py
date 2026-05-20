from __future__ import annotations

from app.parsing.experience_parser import ExperienceParser
from app.parsing.pdf_extractor import Token, TokenLine


def _line(text: str, y: float, font_size: float = 10.0) -> TokenLine:
    token = Token(
        text=text,
        bbox=(10.0, y, 580.0, y + 10.0),
        font_size=font_size,
        page=0,
    )
    return TokenLine(tokens=[token], page=0)


def test_internship_wrapped_bullets_do_not_become_fake_job_headers() -> None:
    lines = [
        _line("Senior Manager, Outgoing Social Sector, AIESEC", 10, 11.0),
        _line("Feb 2025 - Jul 2025", 24),
        _line("• Accomplished successful execution of projects across", 36),
        _line("25+ countries, as measured by volunteer satisfaction gains.", 48),
        _line("Marketing Intern, OPPO", 60, 11.0),
        _line("Jan 2025 - Feb 2025", 72),
        _line("• Achieved a 15% increase in walk-in inquiries by distributing 500+", 84),
        _line("promotional pamphlets across local markets.", 96),
    ]

    entries = ExperienceParser().parse(lines)

    assert len(entries) == 2
    assert entries[0]["job_title"].startswith("Senior Manager")
    assert entries[0]["company"] == "AIESEC"
    assert entries[1]["job_title"].startswith("Marketing Intern")
    assert entries[1]["company"] == "OPPO"

    # Wrapped lines should remain part of bullets and not become new role headers.
    assert any("25+ countries" in bullet for bullet in entries[0]["description"])
    assert any("promotional pamphlets" in bullet for bullet in entries[1]["description"])
    assert all(not str(item["job_title"]).lower().startswith("promotional pamphlets") for item in entries)


def test_company_date_first_with_key_responsibilities_lines() -> None:
    lines = [
        _line("Geekster || Oct 2022 - Present", 10, 11.0),
        _line("Associate Director", 24, 11.0),
        _line("Operations & Curriculum (Data Science)", 36, 11.0),
        _line("Key responsibilities:", 48),
        _line("Designed, Planned and Executed the entire Operations for Full Stack and Data Science.", 60),
        _line("Designed the Curriculum of Data Science.", 72),
        _line("Masai School || Jan 2022 - Sep 2022", 90, 11.0),
        _line("Operation Manager || Curriculum Engineer (Data Science)", 102, 11.0),
        _line("Key responsibilities:", 114),
        _line("Built curriculum and pedagogy of various analytical skills like Excel and Tableau.", 126),
    ]

    entries = ExperienceParser().parse(lines)

    assert len(entries) == 2

    first = entries[0]
    assert first["company"].lower() == "geekster"
    assert "associate director" in first["job_title"].lower()
    assert first["start_date"].lower().startswith("oct")
    assert first["end_date"].lower() == "present"
    assert len(first["description"]) >= 2

    second = entries[1]
    assert second["company"].lower() == "masai school"
    assert "operation manager" in second["job_title"].lower()
    assert len(second["description"]) >= 1


def test_role_date_company_blocks_without_bullets_are_split_correctly() -> None:
    lines = [
        _line("EXPERIENCE", 10, 11.0),
        _line("Business Analyst", 24, 11.0),
        _line("2025 - Present", 36),
        _line("Shwetansh Welfare and Educational Trust", 48),
        _line("Remote", 60),
        _line("Event Management Head", 74, 11.0),
        _line("2024 - Present", 86),
        _line("ANTERIX Club, VIT Bhopal", 98),
        _line("Bhopal, MP", 110),
        _line("Co-Founder & Chairperson", 124, 11.0),
        _line("2024 - 2025", 136),
        _line("VITera Club, VIT Bhopal", 148),
        _line("Bhopal, MP", 160),
    ]

    entries = ExperienceParser().parse(lines)

    assert len(entries) == 3
    assert entries[0]["job_title"] == "Business Analyst"
    assert entries[0]["company"] == "Shwetansh Welfare and Educational Trust"
    assert entries[0]["start_date"] == "2025"
    assert entries[0]["end_date"].lower() == "present"

    assert "event management head" in entries[1]["job_title"].lower()
    assert "anterix" in entries[1]["company"].lower()

    assert "co-founder" in entries[2]["job_title"].lower()
    assert "chairperson" in entries[2]["job_title"].lower()
    assert "vitera" in entries[2]["company"].lower()
