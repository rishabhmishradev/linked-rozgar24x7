"""Tests for deterministic generated-resume validation checks."""

from typing import Any, Dict

from app.llm_engine.resume_validator import (
    validate_word_count,
    validate_action_verbs,
    validate_metrics,
    validate_bullet_count,
    validate_pronouns,
    validate_weak_verbs,
    validate_certifications,
    validate_skills_structure,
    validate_section_order,
    validate_experience_rules,
    validate_generated_resume,
    enforce_generated_resume_rules,
)


def _make_resume(summary_word_count: int = 520) -> Dict[str, Any]:
    summary = " ".join(["impact"] * summary_word_count)
    return {
        "summary": summary,
        "experience": [
            {
                "title": "Engineer",
                "company": "Acme",
                "duration": "01/2022-01/2024",
                "bullets": [
                    "Engineered deployment workflow that reduced release time by 35% across 4 teams",
                    "Optimized data pipeline and cut cloud spend by $120000 while supporting 12 stakeholders",
                    "Coordinated release automation and improved on-time delivery by 22% with cross-functional teams",
                ],
            }
        ],
        "projects": [
            {
                "name": "Resume Builder",
                "bullets": [
                    "Designed scoring pipeline and increased recommendation relevance by 28% across 2 hiring squads",
                    "Implemented rule checks and reduced compliance misses by 41% in 6 pilot reviews",
                    "Automated report export and cut recruiter turnaround time by 33% for 15 stakeholders",
                ],
                "technologies": ["Python", "Streamlit"],
            }
        ],
        "education": "B.Tech in Computer Science",
        "skills": {
            "programming_languages": ["Python", "SQL"],
            "data_science": ["Machine Learning"],
            "data_visualization": ["Power BI"],
            "databases": ["PostgreSQL"],
            "tools": ["Jupyter", "Git"],
        },
        "certifications": ["Python - Learnbay - 2023"],
    }


def test_validate_word_count_passes_for_target_range() -> None:
    resume = _make_resume(520)
    result = validate_word_count(resume)
    assert result["valid"] is True


def test_validate_action_verbs_fails_for_non_approved_starter() -> None:
    resume = _make_resume(520)
    resume["experience"][0]["bullets"][0] = "Createdly service that improved speed by 25%"
    result = validate_action_verbs(resume)
    assert result["valid"] is False


def test_validate_metrics_fails_when_bullet_lacks_numbers() -> None:
    resume = _make_resume(520)
    resume["experience"][0]["bullets"][1] = "Optimized platform reliability for backend systems"
    result = validate_metrics(resume)
    assert result["valid"] is False


def test_validate_generated_resume_aggregates_errors() -> None:
    resume = _make_resume(100)
    resume["experience"][0]["bullets"] = ["Built service with better quality"]
    result = validate_generated_resume(resume)
    assert result["valid"] is False
    assert len(result["errors"]) >= 1


def test_validate_bullet_count_fails_over_limit() -> None:
    resume = _make_resume(520)
    resume["experience"][0]["bullets"] = [
        "Engineered module and reduced defects by 10% with team" for _ in range(21)
    ]
    resume["projects"] = []
    result = validate_bullet_count(resume)
    assert result["valid"] is False


def test_validate_pronouns_fails_when_present() -> None:
    resume = _make_resume(520)
    resume["summary"] = "we delivered measurable outcomes"
    result = validate_pronouns(resume)
    assert result["valid"] is False


def test_validate_weak_verbs_fails_when_present() -> None:
    resume = _make_resume(520)
    resume["experience"][0]["bullets"][0] = "Engineered module and made systems faster by 20%"
    result = validate_weak_verbs(resume)
    assert result["valid"] is False


def test_validate_certifications_fails_when_exceeding_limit() -> None:
    resume = _make_resume(520)
    resume["certifications"] = [f"Cert {idx}" for idx in range(6)]
    result = validate_certifications(resume)
    assert result["valid"] is False


def test_validate_skills_structure_fails_on_missing_category() -> None:
    resume = _make_resume(520)
    del resume["skills"]["tools"]
    result = validate_skills_structure(resume)
    assert result["valid"] is False


def test_validate_section_order_fails_when_keys_reordered() -> None:
    resume = _make_resume(520)
    bad_order_resume = {
        "summary": resume["summary"],
        "skills": resume["skills"],
        "experience": resume["experience"],
        "projects": resume["projects"],
        "education": resume["education"],
        "certifications": resume["certifications"],
    }
    result = validate_section_order(bad_order_resume)
    assert result["valid"] is False


def test_validate_experience_rules_returns_warning_for_more_than_four_bullets() -> None:
    resume = _make_resume(520)
    resume["experience"][0]["bullets"] = [
        "Engineered module and reduced defects by 10% with team" for _ in range(5)
    ]
    result = validate_experience_rules(resume)
    assert result["valid"] is True
    assert result["type"] == "warning"


def test_validate_generated_resume_prioritizes_critical_over_minor_issues() -> None:
    resume = _make_resume(520)
    resume["experience"][0]["bullets"][0] = "Engineered service reliability across regions"
    resume["summary"] = " ".join(["impact"] * 520)

    result = validate_generated_resume(resume)

    # Summary quality is now strict (word/signal constraints).
    assert result["valid"] is False
    assert any("summary exceeds 40 words" in err.lower() for err in result["errors"])

    # Structural issues remain critical.
    bad = {
        "summary": resume["summary"],
        "skills": resume["skills"],
        "experience": resume["experience"],
        "projects": resume["projects"],
        "education": resume["education"],
        "certifications": resume["certifications"],
    }
    blocked = validate_generated_resume(bad)
    assert blocked["valid"] is False
    assert len(blocked["errors"]) >= 1


def test_enforce_generated_resume_rules_normalizes_dates_and_bullets() -> None:
    resume = _make_resume(520)
    resume["experience"][0]["duration"] = "2025 - Present"
    resume["experience"][0]["bullets"] = ["I built backend services"]

    enforced = enforce_generated_resume_rules(resume)

    assert enforced["experience"][0]["duration"] == "01/2025 - Present"
    assert enforced["experience"][0]["bullets"][0].lower().startswith("built")
    assert "i " not in enforced["experience"][0]["bullets"][0].lower()
