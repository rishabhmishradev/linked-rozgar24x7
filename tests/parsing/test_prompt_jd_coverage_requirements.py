from __future__ import annotations

from app.llm_engine.prompt_builder import PromptBuilder


def test_format_jd_data_includes_all_required_and_responsibilities() -> None:
    jd_data = {
        "skills_required": [f"required_{i}" for i in range(8)],
        "skills_optional": [f"optional_{i}" for i in range(6)],
        "skills_inferred_from_intent": [f"intent_{i}" for i in range(4)],
        "responsibilities": [f"responsibility_{i}" for i in range(5)],
    }

    rendered = PromptBuilder._format_jd_data(jd_data)  # pyright: ignore[reportPrivateUsage]

    assert "required_7" in rendered
    assert "optional_5" in rendered
    assert "intent_3" in rendered
    assert "responsibility_4" in rendered


def test_format_jd_coverage_requirements_lists_all_points() -> None:
    user_input = {
        "jd_context": {
            "skills_required": ["sql", "python", "tableau"],
            "skills_optional": ["power bi"],
            "skills_inferred_from_intent": ["data storytelling"],
            "responsibilities": [
                "analyze business data",
                "build dashboards and reports",
                "communicate actionable insights",
            ],
        }
    }

    checklist = PromptBuilder._format_jd_coverage_requirements(user_input)  # pyright: ignore[reportPrivateUsage]

    assert "sql" in checklist
    assert "python" in checklist
    assert "tableau" in checklist
    assert "power bi" in checklist
    assert "data storytelling" in checklist
    assert "analyze business data" in checklist
    assert "build dashboards and reports" in checklist
    assert "communicate actionable insights" in checklist


def test_format_jd_coverage_requirements_supports_alternate_jd_keys() -> None:
    user_input = {
        "jd_context": {
            "required_skills": ["sql", "python"],
            "preferred_skills": ["power bi"],
            "requirements": ["build dashboards", "present findings to stakeholders"],
        }
    }

    checklist = PromptBuilder._format_jd_coverage_requirements(user_input)  # pyright: ignore[reportPrivateUsage]

    assert "sql" in checklist
    assert "python" in checklist
    assert "power bi" in checklist
    assert "build dashboards" in checklist
    assert "present findings to stakeholders" in checklist


def test_compress_generation_input_normalizes_alternate_jd_keys() -> None:
    compressed = PromptBuilder._compress_generation_input(  # pyright: ignore[reportPrivateUsage]
        {
            "jd_context": {
                "job_title": "Data Analyst",
                "required_skills": ["sql", "python"],
                "preferred_skills": ["tableau"],
                "job_responsibilities": [
                    "build dashboards",
                    "communicate actionable insights",
                ],
            }
        }
    )

    jd_context = compressed.get("jd_context", {})
    assert "sql" in jd_context.get("skills_required", [])
    assert "python" in jd_context.get("skills_required", [])
    assert "tableau" in jd_context.get("skills_optional", [])
    assert "build dashboards" in jd_context.get("responsibilities", [])
    assert "communicate actionable insights" in jd_context.get("responsibilities", [])
