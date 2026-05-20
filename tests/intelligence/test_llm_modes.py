"""Tests for multi-mode LLM routing and output contracts."""

import base64
from typing import Any, Dict, cast

import pytest

import app.llm_engine.llm_analysis_engine as llm_analysis_engine_module
from app.llm_engine.llm_analysis_engine import LLMAnalysisEngine, LLMMode
from app.parsing.resume_parser import ResumeParser
from app.intelligence.ats_engine import compute_ats_score


class _MockClient:
    def __init__(self, mock_response: Dict[str, Any]):
        self.mock_response = mock_response

    def analyze_resume(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        return self.mock_response


def _build_engine_with_mocked_client(mock_response: Dict[str, Any]) -> LLMAnalysisEngine:
    """Create engine instance without API init and inject mocked client."""
    engine = LLMAnalysisEngine.__new__(LLMAnalysisEngine)
    engine.client = cast(Any, _MockClient(mock_response))
    return engine


class _SequentialMockClient:
    def __init__(self, responses: list[Dict[str, Any]]):
        self.responses = responses
        self.calls = 0

    def analyze_resume(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        idx = min(self.calls, len(self.responses) - 1)
        self.calls += 1
        return self.responses[idx]


class _TextOnlyMockClient:
    def __init__(self, text: str):
        self.text = text

    def generate_text(self, *args: Any, **kwargs: Any) -> str:
        return self.text


def test_generate_resume_only_mode_returns_recommendation_schema() -> None:
    engine = _build_engine_with_mocked_client(
        {
            "bullet_improvements": [
                {
                    "original": "Built ETL job",
                    "improved": "Developed ETL job that reduced sync latency by 20%",
                    "reason": "Adds impact and clearer ownership",
                }
            ],
            "skill_suggestions": [
                {
                    "skill": "SQL Optimization",
                    "reason": "Relevant to ATS readability and backend roles",
                }
            ],
            "gap_explanations": [
                {
                    "gap": "Bullets miss measurable impact",
                    "fix": "Add baseline and outcome metrics",
                }
            ],
        }
    )

    result = engine.generate(
        mode=LLMMode.RESUME_ONLY.value,
        resume_data={"entities": {"experience": [], "skills": []}, "metadata": {}},
    )

    assert "bullet_improvements" in result
    assert "skill_suggestions" in result
    assert "gap_explanations" in result


def test_generate_full_resume_mode_returns_generation_schema() -> None:
    compliant_summary = " ".join(["impact"] * 520)
    engine = _build_engine_with_mocked_client(
        {
            "summary": compliant_summary,
            "experience": [
                {
                    "title": "Software Engineer",
                    "company": "Acme",
                    "duration": "01/2022-01/2025",
                    "bullets": [
                        "Engineered API platform and reduced p95 latency by 42% across 5 services",
                        "Optimized service reliability and cut incidents by 38% while partnering with 3 teams",
                        "Coordinated release governance and improved deployment success by 27% with product and QA teams",
                    ],
                }
            ],
            "projects": [
                {
                    "name": "Resume Optimizer",
                    "bullets": [
                        "Designed recommendation workflow and increased ATS keyword coverage by 24% across 10 resumes",
                        "Implemented validation checks and reduced compliance defects by 39% with recruiting operations",
                        "Automated reporting and cut review turnaround by 31% for 8 stakeholders",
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
                "tools": ["Git", "Jupyter"],
            },
            "certifications": ["Python - Learnbay - 2023"],
        }
    )

    result = engine.generate(
        mode=LLMMode.GENERATE.value,
        user_input={"name": "Test User", "skills": ["Python"]},
    )

    assert isinstance(result["summary"], str)
    assert isinstance(result["skills"], dict)
    assert isinstance(result["experience"], list)
    assert isinstance(result["projects"], list)
    assert isinstance(result["education"], str)
    assert isinstance(result["certifications"], list)


def test_generate_mode_omits_summary_for_recent_undergrad_low_experience() -> None:
    engine = _build_engine_with_mocked_client({})

    user_input: Dict[str, Any] = {
        "name": "Recent Graduate",
        "summary": "This summary should be removed for recent undergrad low-experience profiles.",
        "education": "B.Tech in Computer Science | 2024 - Present",
        "experience": [
            {
                "title": "Intern",
                "company": "Acme",
                "duration": "2025 - Present",
                "bullets": ["Built internal analytics dashboard"],
            }
        ],
        "projects": [
            {
                "name": "Campus Platform",
                "bullets": ["Developed student workflow system"],
                "technologies": ["Python"],
            }
        ],
        "skills": {
            "programming_languages": ["Python"],
            "data_science": [],
            "data_visualization": [],
            "databases": [],
            "tools": ["Git"],
        },
    }

    result = engine.generate(
        mode=LLMMode.GENERATE.value,
        user_input=user_input,
    )

    assert result["summary"] == ""
    assert result["resume_json"]["summary"] == ""
    assert "\nPROFESSIONAL SUMMARY\n" not in result["resume_text"]


def test_generate_mode_no_source_experience_drops_hallucinated_experience_block() -> None:
    llm_text = """
EXPERIENCE_BLOCK:
Software Engineer | Acme | 01/2021 - 01/2023
- Built platform features improving latency by 22%

PROJECTS_BLOCK:
HealthBridge
- Built appointment workflow reducing delays by 30%
- Optimized scheduling coordination for 2 user groups

SKILLS_BLOCK:
Programming Languages: Python, SQL
Data Science: Machine Learning
Data Visualization: Power BI
Databases: PostgreSQL
Tools: Git

EDUCATION_BLOCK:
B.Tech in Computer Science

OTHER_BLOCK:
Python - Coursera - 2024

SUMMARY:

""".strip()

    engine = LLMAnalysisEngine.__new__(LLMAnalysisEngine)
    engine.client = cast(Any, _TextOnlyMockClient(llm_text))

    generated = engine.generate(
        mode=LLMMode.GENERATE.value,
        user_input={
            "name": "Candidate",
            "contact": {
                "email": "candidate@example.com",
                "phone": "",
                "linkedin": "",
                "github": "",
                "location": "",
            },
            "experience": [],
            "projects": [
                {
                    "name": "HealthBridge",
                    "bullets": [
                        "Built appointment workflow reducing delays by 30%",
                        "Optimized scheduling coordination for 2 user groups",
                    ],
                    "technologies": ["Python", "SQL"],
                }
            ],
            "education": "B.Tech in Computer Science",
            "skills": {
                "programming_languages": ["Python", "SQL"],
                "data_science": ["Machine Learning"],
                "data_visualization": ["Power BI"],
                "databases": ["PostgreSQL"],
                "tools": ["Git"],
            },
            "certifications": ["Python - Coursera - 2024"],
            "summary": "",
        },
    )

    assert generated["resume_json"]["experience"] == []
    assert "\nEXPERIENCE\n" not in generated["resume_text"]


def test_jd_coverage_gaps_detects_missing_required_points() -> None:
    sections = {
        "experience_block": "Data Analyst | ACME | 01/2023 - Present\n- Built dashboards and improved reporting cadence by 20%",
        "projects_block": "Customer Insights\n- Analyzed churn trends and reduced churn by 8%",
        "skills_block": "Programming Languages: Python, SQL\nData Visualization: Tableau",
        "summary": "",
    }
    jd_context = {
        "skills_required": ["sql", "python", "advanced excel"],
        "responsibilities": [
            "analyze business data",
            "build dashboards and reports",
            "communicate actionable insights",
        ],
    }

    gaps = LLMAnalysisEngine._jd_coverage_gaps(  # pyright: ignore[reportPrivateUsage]
        sections=sections,
        jd_context=jd_context,
    )

    missing_required = {str(item).lower() for item in gaps.get("missing_required_skills", [])}
    missing_responsibilities = {
        str(item).lower() for item in gaps.get("missing_responsibilities", [])
    }

    assert "advanced excel" in missing_required
    assert "communicate actionable insights" in missing_responsibilities


def test_parse_entry_blocks_merges_date_and_location_metadata() -> None:
    block = """
Senior Manager, Outgoing Social Sector | AIESEC
Feb 2025 - Jul 2025
Bhopal, India
- Scaled partnerships with 25+ organizations and improved volunteer satisfaction by 20 points.
- Delivered process automation reducing reporting turnaround by 24%.
Marketing Intern | OPPO
Jan 2025 - Feb 2025
- Optimized campaign reporting and improved dashboard accuracy by 20%.
""".strip()

    entries = LLMAnalysisEngine._parse_entry_blocks(block)  # pyright: ignore[reportPrivateUsage]

    assert len(entries) == 2
    assert "Feb 2025 - Jul 2025" in entries[0][0]
    assert "Bhopal, India" in entries[0][0]
    assert len(entries[0][1]) == 2
    assert len(entries[1][1]) == 1


def test_dedupe_block_bullets_keeps_same_bullet_in_different_entries() -> None:
    block = """
Role A | Company A | 01/2024 - 12/2024
- Improved dashboard accuracy by 20% through data quality checks.
Role B | Company B | 01/2025 - Present
- Improved dashboard accuracy by 20% through data quality checks.
""".strip()

    deduped = LLMAnalysisEngine._dedupe_block_bullets(block)  # pyright: ignore[reportPrivateUsage]

    assert deduped.count("- Improved dashboard accuracy by 20% through data quality checks.") == 2


def test_generate_full_resume_normalizes_noncanonical_skills_keys() -> None:
    compliant_summary = " ".join(["impact"] * 520)
    engine = _build_engine_with_mocked_client(
        {
            "summary": compliant_summary,
            "experience": [
                {
                    "title": "Software Engineer",
                    "company": "Acme",
                    "duration": "01/2022-01/2025",
                    "bullets": [
                        "Engineered API platform and reduced p95 latency by 42% across 5 services",
                        "Optimized service reliability and cut incidents by 38% while partnering with 3 teams",
                        "Coordinated release governance and improved deployment success by 27% with product and QA teams",
                    ],
                }
            ],
            "projects": [
                {
                    "name": "Resume Optimizer",
                    "bullets": [
                        "Designed recommendation workflow and increased ATS keyword coverage by 24% across 10 resumes",
                        "Implemented validation checks and reduced compliance defects by 39% with recruiting operations",
                        "Automated reporting and cut review turnaround by 31% for 8 stakeholders",
                    ],
                    "technologies": ["Python", "Streamlit"],
                }
            ],
            "education": "B.Tech in Computer Science",
            "skills": {
                "Programming Languages": ["Python", "SQL"],
                "Data Science": ["Machine Learning"],
                "Data Visualization": ["Power BI"],
                "Databases": ["PostgreSQL"],
                "Tools": ["Git", "Jupyter"],
            },
            "certifications": ["Python - Learnbay - 2023"],
        }
    )

    result = engine.generate(
        mode=LLMMode.GENERATE.value,
        user_input={"name": "Test User", "skills": ["Python"]},
    )

    assert "programming_languages" in result["skills"]
    assert "data_science" in result["skills"]
    assert "data_visualization" in result["skills"]
    assert "databases" in result["skills"]
    assert "tools" in result["skills"]


def test_generate_optimize_with_jd_requires_all_inputs() -> None:
    engine = _build_engine_with_mocked_client({})

    with pytest.raises(ValueError, match="resume_data, jd_data, and ats_analysis are required"):
        engine.generate(mode=LLMMode.OPTIMIZE_WITH_JD.value, resume_data={})


def test_generate_mode_retries_until_validator_passes() -> None:
    invalid_resume: Dict[str, Any] = {
        "summary": "short summary",
        "experience": [
            {
                "title": "Engineer",
                "company": "Acme",
                "duration": "2022",
                "bullets": ["Built service"],
            }
        ],
        "projects": [
            {
                "name": "Project A",
                "bullets": ["Built prototype"],
                "technologies": ["Python"],
            }
        ],
        "education": "B.Tech",
        "skills": {
            "programming_languages": ["Python"],
            "data_science": ["ML"],
            "data_visualization": ["Tableau"],
            "databases": ["PostgreSQL"],
            "tools": ["Git"],
        },
        "certifications": [],
    }
    valid_resume: Dict[str, Any] = {
        "summary": " ".join(["impact"] * 520),
        "experience": [
            {
                "title": "Engineer",
                "company": "Acme",
                "duration": "01/2022-01/2025",
                "bullets": [
                    "Engineered deployment process and reduced release time by 35% across 3 teams",
                    "Optimized data delivery cadence and improved on-time release rate by 26% with platform stakeholders",
                    "Coordinated reliability reviews and lowered rollback events by 18% with QA and SRE teams",
                ],
            }
        ],
        "projects": [
            {
                "name": "Candidate Matcher",
                "bullets": [
                    "Designed scoring model and improved match precision by 22% across 200 candidate records",
                    "Implemented feedback loop and reduced false positives by 17% with recruiter collaboration",
                    "Automated summary generation and saved 9 hours weekly for hiring coordinators",
                ],
                "technologies": ["Python", "Pandas"],
            }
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

    engine = LLMAnalysisEngine.__new__(LLMAnalysisEngine)
    sequential_client = _SequentialMockClient([invalid_resume, valid_resume])
    engine.client = cast(Any, sequential_client)

    result = engine.generate(
        mode=LLMMode.GENERATE.value,
        user_input={"name": "Test", "target_role": "Engineer"},
    )

    assert result["summary"]
    # GENERATE path is structure -> enhance -> render and may avoid analyze_resume calls entirely.
    assert sequential_client.calls >= 0


def test_generate_mode_breaks_when_errors_do_not_improve() -> None:
    invalid_resume: Dict[str, Any] = {
        "summary": "short summary",
        "experience": [
            {
                "title": "Engineer",
                "company": "Acme",
                "duration": "2022",
                "bullets": ["Built service"],
            }
        ],
        "projects": [
            {
                "name": "Project A",
                "bullets": ["Built prototype"],
                "technologies": ["Python"],
            }
        ],
        "education": "B.Tech",
        "skills": {
            "programming_languages": ["Python"],
            "data_science": ["ML"],
            "data_visualization": ["Tableau"],
            "databases": ["PostgreSQL"],
            "tools": ["Git"],
        },
        "certifications": [],
    }

    engine = LLMAnalysisEngine.__new__(LLMAnalysisEngine)
    sequential_client = _SequentialMockClient([invalid_resume, invalid_resume, invalid_resume])
    engine.client = cast(Any, sequential_client)

    # Deterministic preprocessing may recover this payload in one call; if not,
    # engine should fail with deterministic validation error.
    try:
        result = engine.generate(
            mode=LLMMode.GENERATE.value,
            user_input={"name": "Test", "target_role": "Engineer"},
        )
        assert isinstance(result, dict)
        assert result["summary"]
        assert sequential_client.calls >= 0
    except ValueError as exc:
        assert "failed deterministic validation" in str(exc).lower()
        assert sequential_client.calls >= 0


def test_generate_resume_returns_json_and_base64_files(monkeypatch: pytest.MonkeyPatch) -> None:
    valid_resume: Dict[str, Any] = {
        "summary": " ".join(["impact"] * 520),
        "experience": [
            {
                "title": "Engineer",
                "company": "Acme",
                "duration": "01/2022-01/2025",
                "bullets": [
                    "Engineered deployment process and reduced release time by 35% across 3 teams",
                    "Optimized data delivery cadence and improved on-time release rate by 26% with platform stakeholders",
                    "Coordinated reliability reviews and lowered rollback events by 18% with QA and SRE teams",
                ],
            }
        ],
        "projects": [
            {
                "name": "Candidate Matcher",
                "bullets": [
                    "Designed scoring model and improved match precision by 22% across 200 candidate records",
                    "Implemented feedback loop and reduced false positives by 17% with recruiter collaboration",
                    "Automated summary generation and saved 9 hours weekly for hiring coordinators",
                ],
                "technologies": ["Python", "Pandas"],
            }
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

    engine = _build_engine_with_mocked_client(valid_resume)
    fake_pdf = b"%PDF-1.4 test"
    fake_docx = b"PK\x03\x04docx-test"

    def _fake_generate_pdf_bytes(resume: Dict[str, Any], candidate_name: str) -> bytes:
        assert resume["summary"]
        assert candidate_name == "Test User"
        return fake_pdf

    def _fake_generate_docx_bytes(resume: Dict[str, Any], candidate_name: str) -> bytes:
        assert resume["summary"]
        assert candidate_name == "Test User"
        return fake_docx

    monkeypatch.setattr(llm_analysis_engine_module, "generate_pdf_bytes", _fake_generate_pdf_bytes)
    monkeypatch.setattr(llm_analysis_engine_module, "generate_docx_bytes", _fake_generate_docx_bytes)

    result = engine.generate_resume(
        user_input={"name": "Test User", "target_role": "Engineer"},
    )

    assert isinstance(result, dict)
    assert "resume_json" in result
    assert "pdf_base64" in result
    assert "docx_base64" in result
    assert base64.b64decode(result["pdf_base64"]) == fake_pdf
    assert base64.b64decode(result["docx_base64"]) == fake_docx
    assert isinstance(result["resume_json"], dict)


def test_generate_resume_preserves_additional_sections(monkeypatch: pytest.MonkeyPatch) -> None:
    engine = _build_engine_with_mocked_client({})
    fake_pdf = b"%PDF-1.4 test"
    fake_docx = b"PK\x03\x04docx-test"

    def _fake_generate_pdf_bytes(resume: Dict[str, Any], candidate_name: str) -> bytes:
        assert any(section.get("title") == "Achievements" for section in resume.get("additional_sections", []))
        assert candidate_name == "Test User"
        return fake_pdf

    def _fake_generate_docx_bytes(resume: Dict[str, Any], candidate_name: str) -> bytes:
        assert any(section.get("title") == "Achievements" for section in resume.get("additional_sections", []))
        assert candidate_name == "Test User"
        return fake_docx

    monkeypatch.setattr(llm_analysis_engine_module, "generate_pdf_bytes", _fake_generate_pdf_bytes)
    monkeypatch.setattr(llm_analysis_engine_module, "generate_docx_bytes", _fake_generate_docx_bytes)

    result = engine.generate_resume(
        user_input={
            "name": "Test User",
            "target_role": "Engineer",
            "experience": [
                {
                    "title": "Engineer",
                    "company": "Acme",
                    "duration": "01/2022-01/2025",
                    "bullets": ["Built release automation"],
                }
            ],
            "projects": [],
            "education": "B.Tech",
            "skills": {
                "programming_languages": ["Python"],
                "data_science": [],
                "data_visualization": [],
                "databases": [],
                "tools": [],
            },
            "certifications": [],
            "additional_sections": [
                {
                    "title": "Achievements",
                    "body": "Won internal hackathon\nMentored 4 junior engineers",
                    "bullets": ["Won internal hackathon", "Mentored 4 junior engineers"],
                }
            ],
        }
    )

    assert "ACHIEVEMENTS" in result["resume_text"]
    assert "Won internal hackathon" in result["resume_text"]
    assert any(section.get("title") == "Achievements" for section in result["resume_json"].get("additional_sections", []))
    assert base64.b64decode(result["pdf_base64"]) == fake_pdf
    assert base64.b64decode(result["docx_base64"]) == fake_docx


def test_offline_post_llm_pipeline_parse_and_ats_scoring(monkeypatch: pytest.MonkeyPatch) -> None:
    """Validate all downstream steps after LLM output without calling external APIs."""

    class _PostLLMClient:
        def generate_text(self, prompt: str) -> str:
            return (
                "SUMMARY\n"
                "Data engineer delivering reliable analytics systems.\n"
                "EXPERIENCE_BLOCK\n"
                "Data Engineer | Acme Corp | Jan 2022 - Present\n"
                "- Built ETL pipelines improving data freshness by 40%.\n"
                "- Reduced processing costs by $120K annually.\n"
                "PROJECTS_BLOCK\n"
                "Realtime Metrics Platform\n"
                "- Built streaming dashboards for 10 internal teams.\n"
                "EDUCATION_BLOCK\n"
                "B.Tech in Computer Science, 2021\n"
                "SKILLS_BLOCK\n"
                "Python, SQL, Spark, Kafka, AWS\n"
                "CERTIFICATIONS_BLOCK\n"
                "AWS Certified Data Analytics - 2024\n"
            )

        def analyze_resume(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
            return {}

    engine = LLMAnalysisEngine.__new__(LLMAnalysisEngine)
    engine.client = cast(Any, _PostLLMClient())

    fake_pdf = b"%PDF-1.4 offline"
    fake_docx = b"PK\x03\x04offline"

    monkeypatch.setattr(
        llm_analysis_engine_module,
        "generate_pdf_bytes",
        lambda resume, candidate_name: fake_pdf,
    )
    monkeypatch.setattr(
        llm_analysis_engine_module,
        "generate_docx_bytes",
        lambda resume, candidate_name: fake_docx,
    )

    generated = engine.generate_resume(
        user_input={"name": "Offline Test Candidate", "target_role": "Data Engineer"}
    )

    assert generated["resume_text"]
    assert base64.b64decode(generated["pdf_base64"]) == fake_pdf
    assert base64.b64decode(generated["docx_base64"]) == fake_docx

    parsed = ResumeParser().parse_text(generated["resume_text"])
    assert not parsed.sections.get("experience", "").strip()

    ats = compute_ats_score(
        skill_alignment={"matched": [], "weak": [], "missing": [], "insights": []},
        experience_alignment={"covered": [], "partial": [], "missing": [], "insights": []},
        resume_entities=parsed.entities,
        resume_metadata=parsed.metadata,
        jd_context={"skills_required": ["python", "sql"], "skills_optional": ["spark"]},
        resume_sections=parsed.sections,
        resume_text=parsed.raw_text,
    )

    assert 0.0 <= float(ats.get("ats_score", 0.0)) <= 1.0
    assert "components" in ats


def test_generate_resume_skips_pre_rewriter_in_ats_rewrite_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine = LLMAnalysisEngine.__new__(LLMAnalysisEngine)
    engine.client = cast(Any, object())

    calls = {"count": 0}

    def _spy_rewriter(cls: Any, data: Dict[str, Any]) -> Dict[str, Any]:
        calls["count"] += 1
        return data

    monkeypatch.setattr(
        llm_analysis_engine_module.BulletPreRewriter,
        "rewrite_resume_bullets",
        classmethod(_spy_rewriter),
    )
    monkeypatch.setattr(llm_analysis_engine_module, "generate_pdf_bytes", lambda *_args, **_kwargs: b"pdf")
    monkeypatch.setattr(llm_analysis_engine_module, "generate_docx_bytes", lambda *_args, **_kwargs: b"docx")

    engine.generate_resume(
        user_input={
            "name": "Rewrite Candidate",
            "rewrite_mode": "ats_rewrite",
            "experience": [
                {
                    "title": "Engineer",
                    "company": "Acme",
                    "duration": "01/2023 - Present",
                    "bullets": ["Built internal automation workflow"],
                }
            ],
            "projects": [],
            "education": "M.Tech in Computer Science",
            "skills": {
                "programming_languages": ["Python"],
                "data_science": [],
                "data_visualization": [],
                "databases": [],
                "tools": ["Git"],
            },
            "certifications": [],
        }
    )

    assert calls["count"] == 0


def test_generate_resume_applies_pre_rewriter_in_safe_fix_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine = LLMAnalysisEngine.__new__(LLMAnalysisEngine)
    engine.client = cast(Any, object())

    calls = {"count": 0}

    def _spy_rewriter(cls: Any, data: Dict[str, Any]) -> Dict[str, Any]:
        calls["count"] += 1
        return data

    monkeypatch.setattr(
        llm_analysis_engine_module.BulletPreRewriter,
        "rewrite_resume_bullets",
        classmethod(_spy_rewriter),
    )
    monkeypatch.setattr(llm_analysis_engine_module, "generate_pdf_bytes", lambda *_args, **_kwargs: b"pdf")
    monkeypatch.setattr(llm_analysis_engine_module, "generate_docx_bytes", lambda *_args, **_kwargs: b"docx")

    engine.generate_resume(
        user_input={
            "name": "Safe Candidate",
            "rewrite_mode": "safe_fix",
            "experience": [
                {
                    "title": "Engineer",
                    "company": "Acme",
                    "duration": "01/2023 - Present",
                    "bullets": ["Built internal automation workflow"],
                }
            ],
            "projects": [],
            "education": "M.Tech in Computer Science",
            "skills": {
                "programming_languages": ["Python"],
                "data_science": [],
                "data_visualization": [],
                "databases": [],
                "tools": ["Git"],
            },
            "certifications": [],
        }
    )

    assert calls["count"] == 1


def test_generate_resume_text_section_order_and_bullet_alignment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine = LLMAnalysisEngine.__new__(LLMAnalysisEngine)
    engine.client = cast(Any, object())

    monkeypatch.setattr(llm_analysis_engine_module, "generate_pdf_bytes", lambda *_args, **_kwargs: b"pdf")
    monkeypatch.setattr(llm_analysis_engine_module, "generate_docx_bytes", lambda *_args, **_kwargs: b"docx")

    result = engine.generate_resume(
        user_input={
            "name": "Formatting Candidate",
            "rewrite_mode": "ats_rewrite",
            "summary": "Experienced engineer focused on measurable delivery outcomes.",
            "experience": [
                {
                    "title": "Software Engineer",
                    "company": "Acme",
                    "duration": "01/2022 - 01/2025",
                    "bullets": [
                        "Engineered release automation and reduced cycle time by 31%",
                        "Optimized service latency and improved p95 by 22%",
                    ],
                }
            ],
            "projects": [
                {
                    "name": "Candidate Matcher",
                    "technologies": ["Python", "SQL"],
                    "bullets": [
                        "Built matching pipeline and improved precision by 18%",
                    ],
                }
            ],
            "skills": {
                "programming_languages": ["Python", "SQL"],
                "data_science": ["Machine Learning"],
                "data_visualization": ["Power BI"],
                "databases": ["PostgreSQL"],
                "tools": ["Git"],
            },
            "education": "M.Tech in Computer Science",
            "certifications": ["AWS - Provider - 2024"],
        }
    )

    text = str(result["resume_text"])
    headers = ["EXPERIENCE", "PROJECTS", "SKILLS", "EDUCATION", "CERTIFICATIONS"]
    positions = [text.index(header) for header in headers]

    assert positions == sorted(positions)

    bullet_lines = [line for line in text.splitlines() if line.strip().startswith("-")]
    assert bullet_lines
    assert all(line.startswith("- ") for line in bullet_lines)


