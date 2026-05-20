from __future__ import annotations

from typing import Any

from app.intelligence.ats_engine import _collect_resume_bullets, compute_resume_only_score


def test_collect_resume_bullets_includes_experience_description_lines() -> None:
    resume_experience: list[dict[str, Any]] = [
        {
            "company": "Example Corp",
            "description": [
                "Build backend services",
                "Design and ship APIs",
            ],
        }
    ]

    bullets = _collect_resume_bullets(
        resume_experience=resume_experience,
        resume_projects=[],
        resume_text="",
    )

    normalized = {str(value).strip().lower() for value in bullets}
    assert "build backend services" in normalized
    assert "design and ship apis" in normalized


def test_resume_only_does_not_mark_exact_description_responsibilities_missing(
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        "app.intelligence.ats_engine._infer_resume_only_role",
        lambda **kwargs: ("software engineer", 1.0, "test"),
    )

    resume_entities = {
        "skills": {
            "python": {"confidence": 0.9},
            "java": {"confidence": 0.8},
            "sql": {"confidence": 0.8},
        },
        "keywords": ["python", "sql", "api"],
        "experience": [
            {
                "description": [
                    "Build backend services",
                    "Design and ship APIs",
                    "Improve reliability and performance",
                ]
            }
        ],
        "projects": [],
    }
    resume_metadata = {
        "completeness_score": 0.9,
        "parsing_confidence": 0.9,
        "quality_warnings": [],
    }

    result = compute_resume_only_score(
        resume_entities=resume_entities,
        resume_metadata=resume_metadata,
        resume_text="\n".join(
            [
                "Build backend services",
                "Design and ship APIs",
                "Improve reliability and performance",
            ]
        ),
    )

    experience_alignment = result["evidence"]["experience_alignment"]
    assert len(experience_alignment["missing"]) == 0
    assert len(experience_alignment["covered"]) >= 3


def test_resume_only_uses_resume_text_when_experience_fields_are_sparse(
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        "app.intelligence.ats_engine._infer_resume_only_role",
        lambda **kwargs: ("software engineer", 1.0, "test"),
    )

    resume_entities = {
        "skills": {
            "python": {"confidence": 0.9},
            "java": {"confidence": 0.8},
            "sql": {"confidence": 0.8},
        },
        "keywords": ["python", "sql", "api"],
        "experience": [{}],
        "projects": [],
    }
    resume_metadata = {
        "completeness_score": 0.9,
        "parsing_confidence": 0.9,
        "quality_warnings": [],
    }

    resume_text = "\n".join(
        [
            "Build backend services",
            "Design and ship APIs",
            "Improve reliability and performance",
        ]
    )

    result = compute_resume_only_score(
        resume_entities=resume_entities,
        resume_metadata=resume_metadata,
        resume_text=resume_text,
    )

    experience_alignment = result["evidence"]["experience_alignment"]
    assert len(experience_alignment["missing"]) == 0
    assert len(experience_alignment["covered"]) >= 3
