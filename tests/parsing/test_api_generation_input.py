from __future__ import annotations

from typing import Any

from app.api_server import _resume_data_to_generation_input  # pyright: ignore[reportPrivateUsage]


def _flatten_skills(skills_map: dict[str, list[str]]) -> list[str]:
    items: list[str] = []
    for values in skills_map.values():
        items.extend(values)
    return items


def test_generation_input_prefers_section_skills_over_noisy_entity_skill_keys() -> None:
    resume_data: dict[str, Any] = {
        "raw_text": """
RUCHI VOHRA
SKILLS
Technical: MS Excel (Pivot Tables, Charts, Basic Statistics), MS PowerPoint, MS Word, Canva, Google Analytics
Business & Management: Project Management, Leadership, Marketing Strategy
""",
        "sections": {
            "skills": """
Technical: MS Excel (Pivot Tables, Charts, Basic Statistics), MS PowerPoint, MS Word, Canva, Google Analytics
Business & Management: Project Management, Leadership, Marketing Strategy
""",
            "education": "Bachelors of Business Administration | CGPA: 9.84",
            "experience": "Marketing Intern, OPPO\nJan 2025 - Feb 2025\n• Increased walk-in inquiries by 15%",
            "summary": "",
        },
        "entities": {
            "contact": {"name": "RUCHI VOHRA"},
            "experience": [
                {
                    "role": "Marketing Intern, OPPO",
                    "company": "",
                    "duration": "Jan 2025 - Feb 2025",
                    "bullets": ["Increased walk-in inquiries by 15%"],
                }
            ],
            "skills": {
                "backend engineering": {"score": 0.67, "frequency": 0},
                "system design": {"score": 0.62, "frequency": 0},
                "warehouse": {"score": 0.61, "frequency": 0},
            },
            "skill_names": ["backend engineering", "system design", "warehouse"],
            "projects": [],
            "certifications": [],
        },
    }

    generated = _resume_data_to_generation_input(resume_data, fallback_name="RUCHI")
    flattened = [s.lower() for s in _flatten_skills(generated["skills"])]

    assert any("ms excel" in s for s in flattened)
    assert "backend engineering" not in flattened
    assert "system design" not in flattened


def test_generation_input_extracts_project_duration_from_date_prefixed_name() -> None:
    resume_data: dict[str, Any] = {
        "raw_text": "Projects\nFeb 2025 - Apr 2025 HealthBridge\n- Built app",
        "sections": {
            "projects": "Feb 2025 - Apr 2025 HealthBridge\n- Built app",
            "education": "B.Tech in Computer Science",
        },
        "entities": {
            "contact": {"name": "Bhartendu Raj"},
            "experience": [],
            "projects": [
                {
                    "name": "Feb 2025 - Apr 2025 HealthBridge",
                    "bullets": ["Built app"],
                    "technologies": ["Python"],
                }
            ],
            "skills": {},
            "certifications": [],
        },
    }

    generated = _resume_data_to_generation_input(resume_data, fallback_name="Bhartendu")
    assert generated["projects"]

    first = generated["projects"][0]
    assert first["name"] == "HealthBridge"
    assert first["duration"] == "Feb 2025 - Apr 2025"


def test_generation_input_skills_parser_removes_category_label_noise() -> None:
    resume_data: dict[str, Any] = {
        "raw_text": """
SKILLS
Programming Languages: Java, JavaScript, Python, SQL, C/C++, PHP, PL/SQL
Data Science: Machine Learning, Deep Learning, NumPy, Pandas
Tools: Programming Languages, Data Science, Tools, React, Node.js, Git, AWS
""",
        "sections": {
            "skills": """
Programming Languages: Java, JavaScript, Python, SQL, C/C++, PHP, PL/SQL
Data Science: Machine Learning, Deep Learning, NumPy, Pandas
Tools: Programming Languages, Data Science, Tools, React, Node.js, Git, AWS
""",
            "education": "B.Tech in Computer Science",
        },
        "entities": {
            "contact": {"name": "Candidate"},
            "experience": [],
            "projects": [],
            "skills": {},
            "certifications": [],
        },
    }

    generated = _resume_data_to_generation_input(resume_data, fallback_name="Candidate")
    flattened = [s.lower() for s in _flatten_skills(generated["skills"])]

    assert "programming languages" not in flattened
    assert "data science" not in flattened
    assert "tools" not in flattened
    assert "java" in flattened
    assert "react" in flattened


def test_generation_input_keeps_experience_empty_when_absent_in_source() -> None:
    resume_data: dict[str, Any] = {
        "raw_text": "PROJECTS\nHealthBridge\n- Built scheduling workflow",
        "sections": {
            "projects": "HealthBridge\n- Built scheduling workflow",
            "education": "B.Tech in Computer Science",
            "skills": "Programming Languages: Python, SQL",
        },
        "entities": {
            "contact": {"name": "Candidate"},
            "experience": [],
            "projects": [
                {
                    "name": "HealthBridge",
                    "bullets": ["Built scheduling workflow"],
                    "technologies": ["Python"],
                }
            ],
            "skills": {},
            "certifications": [],
        },
    }

    generated = _resume_data_to_generation_input(resume_data, fallback_name="Candidate")
    assert generated["experience"] == []
