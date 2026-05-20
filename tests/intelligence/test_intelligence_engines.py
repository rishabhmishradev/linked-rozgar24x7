from typing import Any

from app.intelligence.ats_engine import compute_ats_score
from app.intelligence.experience_alignment import align_experience
from app.intelligence.gap_analysis import analyze_gaps
from app.intelligence.skill_alignment import align_skills


def test_skill_alignment_uses_confidence_and_importance():
    resume_skills = {
        "python": {"confidence": 0.9},
        "tensorflow": {"confidence": 0.7},
        "sql": {"confidence": 0.8},
    }
    jd_skills = {
        "python": 1.0,
        "pytorch": 0.9,
        "sql": 0.6,
    }

    result = align_skills(
        resume_skills,
        jd_skills,
        top_k_matches=2,
        experience_bullets=["Built and deployed python-based ML services"],
    )

    assert set(result.keys()) == {"matched", "missing", "weak", "insights"}
    combined = result["matched"] + result["weak"]
    assert any(item["jd_skill"] == "python" for item in combined)
    assert any(item["jd_skill"] == "pytorch" for item in result["missing"])
    for item in combined:
        assert "top_matches" in item
        assert isinstance(item["top_matches"], list)
    for insight in result["insights"]:
        assert isinstance(insight, str)


def test_experience_alignment_categorizes_coverage():
    responsibilities = [
        "Design and deploy machine learning models",
        "Lead technical design reviews",
    ]
    bullets = [
        "Designed and deployed machine learning models in production",
        "Mentored junior engineers and led architecture reviews",
    ]

    result = align_experience(
        responsibilities,
        bullets,
        jd_importance={"deploy": 1.0, "documentation": 0.3},
    )

    assert {"covered", "partial", "missing", "insights"}.issubset(result.keys())
    assert result["partial"] == []
    total_aligned = len(result["covered"]) + len(result["missing"])
    assert total_aligned == len(responsibilities)
    for bucket in ("covered", "missing"):
        for item in result[bucket]:
            assert "weighted_score" in item
            assert "importance" in item


def test_gap_analysis_respects_critical_and_optional_rules():
    skill_alignment: dict[str, Any] = {
        "matched": [{"jd_skill": "python", "jd_importance": 1.0, "weighted_score": 0.9}],
        "weak": [{"jd_skill": "docker", "jd_importance": 0.5, "weighted_score": 0.42}],
        "missing": [{"jd_skill": "pytorch", "jd_importance": 0.9, "impact": "high"}],
        "insights": [],
    }
    experience_alignment: dict[str, Any] = {
        "covered": [],
        "partial": [],
        "missing": [{"jd_responsibility": "Deploy ML services", "similarity": 0.2, "importance": 0.95}],
        "insights": [],
    }

    result = analyze_gaps(
        skill_alignment,
        experience_alignment,
        jd_required=["python", "pytorch"],
        jd_optional=["docker"],
    )

    assert set(result.keys()) == {"critical_gaps", "moderate_gaps", "low_priority", "insights"}
    assert any(item.get("type") == "skill_missing" for item in result["critical_gaps"])
    assert any(item.get("type") == "responsibility_missing" for item in result["critical_gaps"])
    assert any(item.get("type") == "skill_weak" for item in result["moderate_gaps"])
    assert all("reason" in item and "impact" in item for item in result["critical_gaps"])


def test_ats_engine_formula_components_present():
    skill_alignment: dict[str, Any] = {
        "matched": [{"jd_importance": 1.0, "weighted_score": 0.8, "cross_signal": "experience_evidence_ok"}],
        "weak": [
            {
                "jd_importance": 0.5,
                "weighted_score": 0.4,
                "cross_signal": "skill_present_but_weak_experience_evidence",
            }
        ],
        "missing": [{"jd_importance": 0.9, "impact": "high"}],
        "insights": [],
    }
    experience_alignment: dict[str, Any] = {
        "covered": [{"similarity": 0.8}],
        "partial": [{"similarity": 0.55}],
        "missing": [],
        "insights": [],
    }
    resume_entities: dict[str, Any] = {
        "experience": [{"bullets": ["Improved latency by 30%", "Built deployment pipeline"]}],
        "keywords": ["python", "docker", "ml"],
    }
    resume_metadata: dict[str, Any] = {
        "completeness_score": 0.8,
        "parsing_confidence": 0.9,
        "quality_warnings": [],
    }
    jd_context = {
        "skills_required": ["python", "pytorch"],
        "skills_optional": ["docker"],
        "tools": ["kubernetes"],
    }

    result = compute_ats_score(
        skill_alignment=skill_alignment,
        experience_alignment=experience_alignment,
        resume_entities=resume_entities,
        resume_metadata=resume_metadata,
        jd_context=jd_context,
    )

    assert "ats_score" in result
    assert "decision" in result
    assert "confidence" in result
    assert "score" in result
    assert "percentile" in result
    assert "fail_reasons" in result
    assert "components" in result
    assert "penalties" in result
    assert 0.0 <= result["ats_score"] <= 1.0
    assert 0 <= int(result["score"]) <= 100
    assert set(result["components"].keys()) == {
        "skill_score",
        "experience_score",
        "intrinsic_experience_score",
        "impact_score",
        "keyword_score",
        "format_score",
        "language_quality_score",
    }
    assert result["penalties"]["critical_missing_applied"] is True
    assert result["decision"] == "FAIL"
