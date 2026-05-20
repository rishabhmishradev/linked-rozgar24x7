from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import app.api_server as api_server


class _FakeParsedResume:
    def to_dict(self) -> dict[str, object]:
        return {
            "raw_text": "Built backend APIs with Python and FastAPI for internal platforms.",
            "entities": {
                "experience": [
                    {
                        "role": "Backend Engineer",
                        "title": "Backend Engineer",
                        "company": "Acme",
                        "bullets": [
                            "Built backend APIs with Python and FastAPI for internal platforms.",
                        ],
                    }
                ],
                "skills": {
                    "technical": ["python", "fastapi", "sql"],
                },
            },
            "metadata": {},
            "sections": {
                "experience": "Backend Engineer\n- Built backend APIs with Python and FastAPI for internal platforms.",
            },
        }


class _FakeResumeParser:
    def parse_file(self, *args: object, **kwargs: object) -> _FakeParsedResume:
        return _FakeParsedResume()


@pytest.mark.parametrize(
    ("role_key", "role_label", "expected_skill", "expected_responsibility"),
    [
        (
            "backend engineer",
            "Backend Engineer",
            "fastapi",
            "design and maintain high-performance backend services",
        ),
        (
            "data analyst",
            "Data Analyst",
            "sql",
            "analyze business data",
        ),
    ],
)
def test_ats_analyze_uses_selected_role_profile_jd_context(
    monkeypatch: pytest.MonkeyPatch,
    role_key: str,
    role_label: str,
    expected_skill: str,
    expected_responsibility: str,
) -> None:
    client = TestClient(api_server.app)
    captured: dict[str, object] = {}

    monkeypatch.setattr(api_server, "ResumeParser", _FakeResumeParser)
    monkeypatch.setattr(api_server, "align_skills", lambda **kwargs: {"missing": [], "weak": []})
    monkeypatch.setattr(api_server, "align_experience", lambda **kwargs: {"aligned": []})

    def _fake_compute_ats_score(**kwargs: object) -> dict[str, object]:
        captured["jd_context"] = kwargs["jd_context"]
        return {
            "score": 88,
            "ats_score": 0.88,
            "visible_component_score": 0.88,
            "confidence": 0.91,
            "decision": "PASS",
            "reasons": ["role profile matched"],
            "fail_reasons": [],
            "components": {
                "skill_score": 0.88,
                "experience_score": 0.88,
                "impact_score": 0.88,
                "format_score": 0.88,
            },
            "evidence": {"skill_alignment": {"missing": [], "weak": []}},
            "rule_engine": {"critical_violations": []},
        }

    monkeypatch.setattr(api_server, "compute_ats_score", _fake_compute_ats_score)
    monkeypatch.setattr(api_server, "_try_persist_ats_submission", lambda **kwargs: object())

    role_profile_response = client.get("/api/v1/role-profile-jd", params={"role": role_key})
    assert role_profile_response.status_code == 200
    jd_text = role_profile_response.json()["jd_text"]

    response = client.post(
        "/api/ats/analyze",
        data={
            "job_description": jd_text,
            "job_role": role_label,
        },
        files={"resume_file": ("resume.pdf", b"%PDF-1.4 fake", "application/pdf")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert payload["mode"] == "jd"
    assert payload["target_role"] == role_label
    assert payload["ats_score"] == 88

    jd_context = captured["jd_context"]
    assert isinstance(jd_context, dict)
    assert expected_skill in jd_context.get("skills_required", [])
    assert expected_responsibility in jd_context.get("responsibilities", [])


def test_ats_analyze_resume_only_uses_selected_benchmark_role(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = TestClient(api_server.app)
    captured: dict[str, object] = {}

    monkeypatch.setattr(api_server, "ResumeParser", _FakeResumeParser)

    def _fake_compute_resume_only_score(**kwargs: object) -> dict[str, object]:
        captured["benchmark_role"] = kwargs.get("benchmark_role")
        return {
            "mode": "resume_only",
            "inferred_role": "software engineer",
            "benchmark_role": str(kwargs.get("benchmark_role") or ""),
            "ats_score": 0.73,
            "confidence": 0.84,
            "decision": "BORDERLINE",
            "reasons": ["resume-only benchmark matched"],
            "fail_reasons": [],
            "components": {"skill_score": 0.7, "experience_score": 0.72, "impact_score": 0.74, "format_score": 0.76},
            "evidence": {"skill_alignment": {"missing": [], "weak": []}},
        }

    monkeypatch.setattr(api_server, "compute_resume_only_score", _fake_compute_resume_only_score)
    monkeypatch.setattr(api_server, "_try_persist_ats_submission", lambda **kwargs: object())

    response = client.post(
        "/api/ats/analyze",
        data={
            "job_role": "Backend Engineer",
            "benchmark_role": "backend engineer",
        },
        files={"resume_file": ("resume.pdf", b"%PDF-1.4 fake", "application/pdf")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert payload["mode"] == "resume_only"
    assert payload["target_role"] == "Backend Engineer"
    assert payload["ats_score"] == 73
    assert captured["benchmark_role"] == "backend engineer"


def test_ats_analyze_custom_role_hint_falls_back_to_benchmark_role(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = TestClient(api_server.app)
    captured: dict[str, object] = {}

    monkeypatch.setattr(api_server, "ResumeParser", _FakeResumeParser)

    def _fake_compute_resume_only_score(**kwargs: object) -> dict[str, object]:
        captured["benchmark_role"] = kwargs.get("benchmark_role")
        return {
            "mode": "resume_only",
            "inferred_role": "sales manager",
            "benchmark_role": str(kwargs.get("benchmark_role") or ""),
            "ats_score": 0.81,
            "confidence": 0.88,
            "decision": "PASS",
            "reasons": ["custom role hint resolved to backend benchmark role"],
            "fail_reasons": [],
            "components": {"skill_score": 0.8, "experience_score": 0.82, "impact_score": 0.8, "format_score": 0.82},
            "evidence": {"skill_alignment": {"missing": [], "weak": []}},
        }

    monkeypatch.setattr(api_server, "compute_resume_only_score", _fake_compute_resume_only_score)
    monkeypatch.setattr(api_server, "_try_persist_ats_submission", lambda **kwargs: object())

    response = client.post(
        "/api/ats/analyze",
        data={
            "job_description": "sales manager",
            "job_role": "Other",
        },
        files={"resume_file": ("resume.pdf", b"%PDF-1.4 fake", "application/pdf")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert payload["mode"] == "resume_only"
    assert payload["target_role"] == "Sales Manager"
    assert payload["ats_score"] == 81
    assert captured["benchmark_role"] == "sales manager"


def test_ats_analyze_backfills_sparse_custom_jd_skills_from_raw_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = TestClient(api_server.app)
    captured: dict[str, object] = {}

    monkeypatch.setattr(api_server, "ResumeParser", _FakeResumeParser)
    monkeypatch.setattr(
        api_server,
        "_build_scoring_jd_context",
        lambda *args, **kwargs: {
            "skills_required": [],
            "skills_optional": [],
            "responsibilities": ["build dashboards for business stakeholders"],
            "parse_warnings": ["skills_required_extraction_low_confidence"],
            "raw": (
                "We are looking for a data analyst with Python, SQL, and Tableau experience "
                "to build dashboards for business stakeholders."
            ),
            "importance_weights": {},
        },
    )
    monkeypatch.setattr(api_server, "align_skills", lambda **kwargs: {"missing": [], "weak": []})
    monkeypatch.setattr(api_server, "align_experience", lambda **kwargs: {"aligned": []})

    def _fake_compute_ats_score(**kwargs: object) -> dict[str, object]:
        captured["jd_context"] = kwargs["jd_context"]
        return {
            "score": 86,
            "ats_score": 0.86,
            "visible_component_score": 0.86,
            "confidence": 0.9,
            "decision": "PASS",
            "reasons": ["sparse jd skill fallback applied"],
            "fail_reasons": [],
            "components": {
                "skill_score": 0.86,
                "experience_score": 0.86,
                "impact_score": 0.86,
                "format_score": 0.86,
            },
            "evidence": {"skill_alignment": {"missing": [], "weak": []}},
            "rule_engine": {"critical_violations": []},
        }

    monkeypatch.setattr(api_server, "compute_ats_score", _fake_compute_ats_score)
    monkeypatch.setattr(api_server, "_try_persist_ats_submission", lambda **kwargs: object())

    response = client.post(
        "/api/ats/analyze",
        data={
            "job_description": (
                "We are looking for a data analyst with Python, SQL, and Tableau experience "
                "to build dashboards for business stakeholders."
            ),
            "job_role": "Other",
        },
        files={"resume_file": ("resume.pdf", b"%PDF-1.4 fake", "application/pdf")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert payload["mode"] == "jd"
    assert payload["ats_score"] == 86

    jd_context = captured["jd_context"]
    assert isinstance(jd_context, dict)
    assert "python" in jd_context.get("skills_required", [])
    assert "sql" in jd_context.get("skills_required", [])
    assert "tableau" in jd_context.get("skills_required", [])


def test_ats_analyze_backfills_missing_custom_jd_responsibilities_from_raw_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = TestClient(api_server.app)
    captured: dict[str, object] = {}

    monkeypatch.setattr(api_server, "ResumeParser", _FakeResumeParser)
    monkeypatch.setattr(
        api_server,
        "parse_job_description",
        lambda *_args, **_kwargs: {
            "skills_required": ["python", "fastapi", "sql"],
            "skills_optional": [],
            "responsibilities": [],
            "parse_warnings": ["responsibilities_extraction_low_confidence"],
            "raw": (
                "Build and maintain FastAPI services, optimize SQL queries, "
                "collaborate with product teams, and improve API performance."
            ),
            "importance_weights": {},
        },
    )
    monkeypatch.setattr(api_server, "align_skills", lambda **kwargs: {"missing": [], "weak": []})

    def _fake_align_experience(**kwargs: object) -> dict[str, object]:
        captured["jd_responsibilities"] = kwargs.get("jd_responsibilities")
        return {"covered": [], "missing": []}

    def _fake_compute_ats_score(**kwargs: object) -> dict[str, object]:
        captured["jd_context"] = kwargs["jd_context"]
        return {
            "score": 84,
            "ats_score": 0.84,
            "visible_component_score": 0.84,
            "confidence": 0.9,
            "decision": "PASS",
            "reasons": ["responsibilities backfilled from raw custom jd"],
            "fail_reasons": [],
            "components": {
                "skill_score": 0.84,
                "experience_score": 0.84,
                "impact_score": 0.84,
                "format_score": 0.84,
            },
            "evidence": {"skill_alignment": {"missing": [], "weak": []}},
            "rule_engine": {"critical_violations": []},
        }

    monkeypatch.setattr(api_server, "align_experience", _fake_align_experience)
    monkeypatch.setattr(api_server, "compute_ats_score", _fake_compute_ats_score)
    monkeypatch.setattr(api_server, "_try_persist_ats_submission", lambda **kwargs: object())

    response = client.post(
        "/api/ats/analyze",
        data={
            "job_description": (
                "Build and maintain FastAPI services, optimize SQL queries, "
                "collaborate with product teams, and improve API performance."
            ),
            "job_role": "Other",
        },
        files={"resume_file": ("resume.pdf", b"%PDF-1.4 fake", "application/pdf")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert payload["mode"] == "jd"
    assert payload["ats_score"] == 84

    jd_context = captured["jd_context"]
    assert isinstance(jd_context, dict)
    assert jd_context.get("responsibilities")
    assert "responsibilities_backfilled_from_raw_jd_text" in jd_context.get("parse_warnings", [])

    jd_responsibilities = captured["jd_responsibilities"]
    assert isinstance(jd_responsibilities, list)
    assert len(jd_responsibilities) >= 1


def test_ats_analyze_custom_jd_score_uses_visible_four_section_average(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = TestClient(api_server.app)

    monkeypatch.setattr(api_server, "ResumeParser", _FakeResumeParser)
    monkeypatch.setattr(
        api_server,
        "_build_scoring_jd_context",
        lambda *args, **kwargs: {
            "skills_required": ["python", "fastapi", "sql"],
            "skills_optional": ["aws"],
            "responsibilities": [
                "build backend APIs",
                "improve system performance",
                "collaborate with product teams",
            ],
            "importance_weights": {},
            "raw": (
                "We need a backend engineer with Python, FastAPI, SQL, and cloud experience. "
                "Responsibilities include building APIs, improving system performance, and "
                "collaborating with product teams to deliver measurable business outcomes."
            ),
        },
    )
    monkeypatch.setattr(api_server, "align_skills", lambda **kwargs: {"missing": [], "weak": []})
    monkeypatch.setattr(api_server, "align_experience", lambda **kwargs: {"covered": [], "missing": []})

    def _fake_compute_ats_score(**kwargs: object) -> dict[str, object]:
        return {
            "score": 41,
            "ats_score": 0.41,
            "visible_component_score": 0.41,
            "confidence": 0.94,
            "decision": "FAIL",
            "reasons": ["hidden banding lowered the score"],
            "fail_reasons": ["keyword gate"],
            "components": {
                "skill_score": 0.97,
                "experience_score": 0.95,
                "impact_score": 0.72,
                "format_score": 0.96,
            },
            "evidence": {"skill_alignment": {"missing": [], "weak": []}},
            "rule_engine": {"critical_violations": ["keyword gate"]},
        }

    monkeypatch.setattr(api_server, "compute_ats_score", _fake_compute_ats_score)
    monkeypatch.setattr(api_server, "_try_persist_ats_submission", lambda **kwargs: object())

    response = client.post(
        "/api/ats/analyze",
        data={
            "job_description": (
                "We need a backend engineer with Python, FastAPI, SQL, and cloud experience. "
                "Responsibilities include building APIs, improving system performance, and "
                "collaborating with product teams to deliver measurable business outcomes."
            ),
            "job_role": "Other",
        },
        files={"resume_file": ("resume.pdf", b"%PDF-1.4 fake", "application/pdf")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["mode"] == "jd"
    assert payload["ats_score"] == 90
    assert payload["score"] == 90
    assert payload["decision"] == "PASS"
    assert [item["score"] for item in payload["breakdown"]] == [97, 95, 72, 96]
