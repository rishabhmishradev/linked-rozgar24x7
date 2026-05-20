from __future__ import annotations

from app.parsing.resume_parser import ResumeParser
from app.parsing.structured_utils import extract_validated_links, parse_certification_lines, parse_project_section_lines


def test_stacked_experience_company_date_role_location_is_parsed() -> None:
    resume = """Jane Doe
jane@example.com

EXPERIENCE
AIESEC
02/2025 - 07/2025
Senior Manager, Outgoing Social Sector
Remote
- Led international volunteer programs across 25 countries.
"""

    result = ResumeParser().parse_text(resume)
    experience = result.entities["experience"]

    assert len(experience) == 1
    assert experience[0]["company"] == "AIESEC"
    assert experience[0]["role"] == "Senior Manager, Outgoing Social Sector"
    assert experience[0]["location"] == "Remote"
    assert experience[0]["start_date"] == "02/2025"
    assert experience[0]["end_date"] == "07/2025"
    assert experience[0]["duration_months"] == 6
    assert experience[0]["is_present"] is False


def test_inline_and_role_at_company_formats_are_parsed() -> None:
    resume = """Alex Dev
alex@example.com

EXPERIENCE
Software Engineer | OpenAI | Jan 2023 - Dec 2023
- Built internal evaluation tooling.
Data Analyst at Swiggy
2022 - 2022
- Automated reporting workflows.
"""

    result = ResumeParser().parse_text(resume)
    experience = result.entities["experience"]

    assert len(experience) == 2
    assert experience[0]["role"] == "Software Engineer"
    assert experience[0]["company"] == "OpenAI"
    assert experience[1]["role"] == "Data Analyst"
    assert experience[1]["company"] == "Swiggy"


def test_short_internship_and_total_experience_months_are_not_truncated() -> None:
    resume = """Pat Intern
pat@example.com

EXPERIENCE
OPPO
02/2025 - 07/2025
Marketing Intern
- Improved walk-in inquiries by 15%.
"""

    result = ResumeParser().parse_text(resume)

    assert result.entities["experience"][0]["duration_months"] == 6
    assert result.entities["total_experience_months"] == 6
    assert result.entities["total_experience_years_float"] == 0.5
    assert result.entities["total_experience_display"] == "6 months"


def test_overlapping_jobs_are_merged_before_total_experience_sum() -> None:
    resume = """Overlap Candidate
overlap@example.com

EXPERIENCE
Engineer | Razorpay | Jan 2024 - Dec 2024
- Built payment orchestration services.
Consultant | Zomato | Jun 2024 - Jan 2025
- Supported platform migration.
"""

    result = ResumeParser().parse_text(resume)

    assert result.entities["total_experience_months"] == 13
    assert result.entities["total_experience_years_float"] == 1.08


def test_present_and_standalone_company_names_are_supported() -> None:
    resume = """Present Candidate
present@example.com

EXPERIENCE
OPPO
Jan 2026 - Present
Marketing Intern
- Drove campus outreach programs.
"""

    result = ResumeParser().parse_text(resume)
    entry = result.entities["experience"][0]

    assert entry["company"] == "OPPO"
    assert entry["role"] == "Marketing Intern"
    assert entry["is_present"] is True
    assert entry["duration_months"] > 0


def test_wrapped_bullets_do_not_bleed_into_next_job() -> None:
    resume = """Wrap Candidate
wrap@example.com

EXPERIENCE
AIESEC
Feb 2025 - Jul 2025
Senior Manager, Outgoing Social Sector
- Accomplished successful execution of projects across
25+ countries, as measured by volunteer satisfaction gains.
OPPO
Jan 2025 - Feb 2025
Marketing Intern
- Achieved a 15% increase in walk-in inquiries by distributing 500+
promotional pamphlets across local markets.
"""

    result = ResumeParser().parse_text(resume)
    experience = result.entities["experience"]

    assert len(experience) == 2
    assert experience[0]["company"] == "AIESEC"
    assert experience[1]["company"] == "OPPO"
    assert "OPPO" not in experience[0]["bullets"][0]
    assert "25+ countries" in experience[0]["bullets"][0]
    assert "promotional pamphlets" in experience[1]["bullets"][0]


def test_project_parser_separates_title_organization_tools_and_bullets() -> None:
    projects = parse_project_section_lines(
        [
            "Resume Scorer | OpenAI | Python, FastAPI, PostgreSQL",
            "- Built ATS scoring APIs for resume benchmarking.",
            "- Added section-aware evidence tracing.",
        ]
    )

    assert projects == [
        {
            "title": "Resume Scorer",
            "organization": "OpenAI",
            "tools": ["Python", "FastAPI", "PostgreSQL"],
            "bullets": [
                "Built ATS scoring APIs for resume benchmarking.",
                "Added section-aware evidence tracing.",
            ],
            "name": "Resume Scorer",
            "technologies": ["Python", "FastAPI", "PostgreSQL"],
            "text": "Resume Scorer | OpenAI",
            "description": "Built ATS scoring APIs for resume benchmarking.\nAdded section-aware evidence tracing.",
            "link": None,
        }
    ]


def test_project_parser_handles_org_then_title_and_tools() -> None:
    projects = parse_project_section_lines(
        [
            "OPPO",
            "Study on Consumer Preference of Smartphones | SQL, Power BI, Tableau, Excel",
            "- Built a comparative smartphone preference dashboard.",
        ]
    )

    assert projects[0]["title"] == "Study on Consumer Preference of Smartphones"
    assert projects[0]["organization"] == "OPPO"
    assert projects[0]["tools"] == ["SQL", "Power BI", "Tableau", "Excel"]


def test_project_parser_handles_title_and_tools_before_org() -> None:
    projects = parse_project_section_lines(
        [
            "Study on Consumer Preference of Smartphones | SQL, Power BI, Tableau, Excel",
            "OPPO",
            "- Built a comparative smartphone preference dashboard.",
        ]
    )

    assert projects[0]["title"] == "Study on Consumer Preference of Smartphones"
    assert projects[0]["organization"] == "OPPO"
    assert projects[0]["tools"] == ["SQL", "Power BI", "Tableau", "Excel"]


def test_certification_parser_returns_structured_objects() -> None:
    certifications = parse_certification_lines(
        [
            "AWS Certified Cloud Practitioner | Amazon Web Services | 2024 | Credential ID ABC-123",
        ]
    )

    assert certifications == [
        {
            "name": "AWS Certified Cloud Practitioner",
            "issuer": "Amazon Web Services",
            "year": "2024",
            "credential_id": "ABC-123",
            "text": "AWS Certified Cloud Practitioner | Amazon Web Services | 2024",
        }
    ]


def test_certification_year_only_line_is_attached_to_previous_record() -> None:
    certifications = parse_certification_lines(
        [
            "Data Analytics Job Simulation | Deloitte (via Forage)",
            "2025",
        ]
    )

    assert certifications == [
        {
            "name": "Data Analytics Job Simulation",
            "issuer": "Deloitte (via Forage)",
            "year": "2025",
            "credential_id": None,
            "text": "Data Analytics Job Simulation | Deloitte (via Forage) | 2025",
        }
    ]


def test_multiple_certifications_with_year_only_lines_are_paired_correctly() -> None:
    certifications = parse_certification_lines(
        [
            "Data Analytics Job Simulation | Deloitte (via Forage)",
            "2025",
            "Google Data Analytics Professional Certificate | Coursera",
            "2024",
        ]
    )

    assert certifications == [
        {
            "name": "Data Analytics Job Simulation",
            "issuer": "Deloitte (via Forage)",
            "year": "2025",
            "credential_id": None,
            "text": "Data Analytics Job Simulation | Deloitte (via Forage) | 2025",
        },
        {
            "name": "Google Data Analytics Professional Certificate",
            "issuer": "Coursera",
            "year": "2024",
            "credential_id": None,
            "text": "Google Data Analytics Professional Certificate | Coursera | 2024",
        },
    ]


def test_placeholder_linkedin_is_rejected() -> None:
    links = extract_validated_links(
        "LinkedIn: https://linkedin.com/in/your-profile-url GitHub: https://github.com/real-user",
    )

    assert links["linkedin"] is None
    assert links["github"] == "https://github.com/real-user"


def test_skill_normalization_deduplicates_composite_entries() -> None:
    resume = """Skill Candidate
skill@example.com

SKILLS
Python (Pandas, NumPy), SQL
"""

    result = ResumeParser().parse_text(resume)
    skills = result.entities["skills"]

    assert "python" in skills
    assert "pandas" in skills
    assert "numpy" in skills
    assert "python (pandas, numpy)" not in skills
    assert skills["python"]["child_skills"] == ["numpy", "pandas"]


def test_metadata_uses_month_based_experience_summary() -> None:
    resume = """Seven Month Candidate
seven@example.com

EXPERIENCE
OPPO
02/2025 - 08/2025
Marketing Intern
- Improved campus conversion campaigns.
"""

    result = ResumeParser().parse_text(resume)

    assert result.entities["total_experience_months"] == 7
    assert result.metadata["estimated_experience_months"] == 7
    assert result.metadata["estimated_experience_years_float"] == 0.58
    assert result.metadata["estimated_experience_years"] == 0.58
