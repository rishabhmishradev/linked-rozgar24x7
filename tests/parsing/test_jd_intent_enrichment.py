from __future__ import annotations

from typing import Any

from app.api_server import _resume_data_to_generation_input  # pyright: ignore[reportPrivateUsage]
from app.parsing.jd_parser import parse_job_description


def test_jd_parser_extracts_semantic_intent_clusters() -> None:
    jd_text = """
    Responsibilities:
    - Analyze customer behavior and communicate actionable insights to stakeholders.
    - Work cross-functional with product and engineering to improve retention KPIs.
    """

    parsed = parse_job_description(jd_text)

    intent_clusters = parsed.get("responsibility_intents", [])
    inferred_skills = {str(item).lower() for item in parsed.get("skills_inferred_from_intent", [])}
    optional_skills = {str(item).lower() for item in parsed.get("skills_optional", [])}

    assert isinstance(intent_clusters, list)
    assert any(str(item.get("cluster", "")).strip() for item in intent_clusters if isinstance(item, dict))
    assert "data storytelling" in inferred_skills
    assert "stakeholder communication" in inferred_skills
    assert "business impact" in inferred_skills
    assert "data storytelling" in optional_skills


def test_generation_input_includes_raw_text_context_enrichment() -> None:
    resume_data: dict[str, Any] = {
        "raw_text": "Built dashboards to analyze customer trends and present insights to business stakeholders.",
        "sections": {
            "skills": "Python, SQL, Tableau",
            "experience": "Data Analyst | ACME | 01/2023 - Present",
            "education": "B.Tech in Computer Science",
        },
        "entities": {
            "contact": {"name": "Candidate"},
            "experience": [
                {
                    "role": "Data Analyst",
                    "company": "ACME",
                    "duration": "01/2023 - Present",
                    "bullets": ["Built dashboards and analyzed customer trends."],
                }
            ],
            "skills": ["Python", "SQL", "Tableau"],
            "projects": [],
            "certifications": [],
        },
    }

    generation_input = _resume_data_to_generation_input(resume_data, fallback_name="Candidate")

    assert generation_input.get("raw_resume_text")
    assert generation_input.get("generation_input_mode") == "raw_text_plus_hints_v2"

    enrichment = generation_input.get("context_enrichment", {})
    inferred = {str(item).lower() for item in enrichment.get("inferred_skills", [])}

    assert "data visualization" in inferred
    assert "data storytelling" in inferred
