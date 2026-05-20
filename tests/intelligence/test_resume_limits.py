"""Tests for strict section-entry limits in generated resumes."""

from typing import Any, Dict

from app.llm_engine.resume_validator import validate_entry_limits


def _base_resume() -> Dict[str, Any]:
    return {
        "summary": " ".join(["impact"] * 520),
        "experience": [
            {
                "title": "Engineer",
                "company": "Acme",
                "duration": "01/2022-01/2025",
                "bullets": [
                    "Engineered deployment process and reduced release time by 35% across 3 teams",
                    "Optimized data delivery cadence and improved on-time release rate by 26% with platform stakeholders",
                ],
            },
            {
                "title": "Analyst",
                "company": "Beta",
                "duration": "01/2020-12/2021",
                "bullets": [
                    "Analyzed operational data and reduced reporting lag by 41% across 2 units",
                    "Automated ETL checks and improved data quality coverage by 28%",
                ],
            },
        ],
        "projects": [
            {
                "name": "Project A",
                "bullets": [
                    "Designed scoring model and improved match precision by 22%",
                    "Implemented feedback loop and reduced false positives by 17%",
                ],
                "technologies": ["Python", "Pandas"],
            },
            {
                "name": "Project B",
                "bullets": [
                    "Automated summary generation and saved 9 hours weekly",
                    "Optimized query plans and reduced runtime by 34%",
                ],
                "technologies": ["SQL", "PostgreSQL"],
            },
        ],
        "education": "B.Tech",
        "skills": {
            "programming_languages": ["Python", "SQL"],
            "data_science": ["ML"],
            "data_visualization": ["Tableau"],
            "databases": ["PostgreSQL"],
            "tools": ["Git"],
        },
        "certifications": ["Python - Learnbay - 2023"],
    }


def test_validate_entry_limits_passes_with_max_three_experience_entries() -> None:
    result = validate_entry_limits(_base_resume())
    assert result["valid"] is True
    assert result["type"] == "ok"


def test_validate_entry_limits_fails_when_experience_exceeds_limit() -> None:
    resume = _base_resume()
    resume["experience"].append(
        {
            "title": "Intern",
            "company": "Gamma",
            "duration": "01/2019-12/2019",
            "bullets": [
                "Implemented monitoring checks and reduced alerts by 15%",
                "Coordinated dashboard updates and improved weekly visibility by 20%",
            ],
        }
    )
    resume["experience"].append(
        {
            "title": "Junior Analyst",
            "company": "Delta",
            "duration": "01/2018-12/2018",
            "bullets": [
                "Analyzed process metrics and improved reporting quality by 12%",
                "Supported tooling updates and reduced manual effort by 18%",
            ],
        }
    )
    result = validate_entry_limits(resume)
    assert result["valid"] is False
    assert "Experience entries exceed limit" in str(result["error"])


def test_validate_entry_limits_fails_when_projects_exceed_limit() -> None:
    resume = _base_resume()
    resume["projects"].append(
        {
            "name": "Project C",
            "bullets": [
                "Engineered API layer and improved throughput by 19%",
                "Reduced test runtime by 23% with selective fixtures",
            ],
            "technologies": ["FastAPI", "Pytest"],
        }
    )
    resume["projects"].append(
        {
            "name": "Project D",
            "bullets": [
                "Built forecasting helper and improved planning quality by 16%",
                "Reduced manual handoffs by 21% through automation scripts",
            ],
            "technologies": ["Python", "Airflow"],
        }
    )
    resume["projects"].append(
        {
            "name": "Project E",
            "bullets": [
                "Designed dashboard filters and improved analyst productivity by 18%",
                "Streamlined data joins and cut refresh duration by 25%",
            ],
            "technologies": ["SQL", "Power BI"],
        }
    )
    resume["projects"].append(
        {
            "name": "Project F",
            "bullets": [
                "Created quality checks and reduced data defects by 22%",
                "Improved deployment cadence by 14% with CI checks",
            ],
            "technologies": ["GitHub Actions", "Pytest"],
        }
    )
    result = validate_entry_limits(resume)
    assert result["valid"] is False
    assert "Projects exceed limit" in str(result["error"])
