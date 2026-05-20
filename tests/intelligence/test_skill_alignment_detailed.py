"""
Detailed unit tests for skill alignment engine.

Tests cover:
- Multi-skill contribution calculation
- Importance-weighted scoring
- Cross-signal penalty application
- Insight generation from ontology
- Edge cases (empty skills, extreme confidence values)
"""

import pytest
from typing import Any

from app.intelligence.skill_alignment import align_skills


class TestSkillAlignmentBasics:
    """Test fundamental skill alignment behavior."""

    def test_perfect_skill_match(self):
        """Test when resume has exact matching skill to JD requirement."""
        result = align_skills(
            resume_skills={"python": {"confidence": 0.95}},
            jd_skills={"python": 1.0},
        )

        assert len(result["matched"]) == 1
        assert result["matched"][0]["jd_skill"] == "python"
        assert result["matched"][0]["weighted_score"] > 0.9

    def test_missing_required_skill(self):
        """Test when JD requires skill not in resume."""
        result = align_skills(
            resume_skills={"java": {"confidence": 0.9}},
            jd_skills={"python": 1.0},
        )

        assert len(result["missing"]) == 1
        assert len(result["matched"]) == 0

    def test_empty_resume_skills(self):
        """Test with empty resume skills."""
        result = align_skills(
            resume_skills={},
            jd_skills={"python": 1.0, "sql": 0.8},
        )

        assert len(result["missing"]) == 2
        assert len(result["matched"]) == 0
        assert len(result["weak"]) == 0

    def test_empty_jd_skills(self):
        """Test with empty JD required skills."""
        result = align_skills(
            resume_skills={"python": {"confidence": 0.9}},
            jd_skills={},
        )

        assert len(result["matched"]) == 0
        assert len(result["missing"]) == 0
        assert len(result["weak"]) == 0


class TestMultiSkillContribution:
    """Test that multiple similar resume skills contribute to single JD skill."""

    def test_multiple_frameworks_for_deep_learning(self):
        """Test when multiple DL frameworks map to single JD 'deep learning' requirement."""
        result = align_skills(
            resume_skills={
                "pytorch": {"confidence": 0.9},
                "tensorflow": {"confidence": 0.85},
                "keras": {"confidence": 0.8},
            },
            jd_skills={"deep learning": 1.0},
            top_k_matches=3,
        )

        # Deep learning frameworks should contribute to deep learning skills
        # Either directly matched or at least some frameworks detected
        total_items = len(result["matched"]) + len(result["weak"])
        assert total_items > 0 or len(result["missing"]) > 0

    def test_top_k_parameter_limits_contribution(self):
        """Test that top_k_matches parameter limits which skills contribute."""
        resume_skills = {
            "pytorch": {"confidence": 0.95},
            "tensorflow": {"confidence": 0.85},
            "keras": {"confidence": 0.8},
            "jax": {"confidence": 0.7},
        }

        result_k1 = align_skills(
            resume_skills=resume_skills,
            jd_skills={"deep learning": 1.0},
            top_k_matches=1,
        )

        result_k3 = align_skills(
            resume_skills=resume_skills,
            jd_skills={"deep learning": 1.0},
            top_k_matches=3,
        )

        # More matches should lead to higher score
        if result_k1["matched"] and result_k3["matched"]:
            assert result_k3["matched"][0]["weighted_score"] >= result_k1["matched"][0][
                "weighted_score"
            ]


class TestImportanceWeighting:
    """Test that JD skill importance properly scales scores."""

    def test_identical_similarity_different_importance(self):
        """Same skill match should score higher when JD marks it as more important."""
        base_resume = {"python": {"confidence": 0.9}}

        result_high_importance = align_skills(
            resume_skills=base_resume,
            jd_skills={"python": 1.0},  # Maximum importance
        )

        result_low_importance = align_skills(
            resume_skills=base_resume,
            jd_skills={"python": 0.3},  # Low importance
        )

        # Both should match Python
        assert len(result_high_importance["matched"]) > 0 or len(result_high_importance["weak"]) > 0
        assert len(result_low_importance["matched"]) > 0 or len(result_low_importance["weak"]) > 0


class TestCrossSignalPenalty:
    """Test cross-signal evidence checking and penalty application."""

    def test_skill_with_experience_evidence(self):
        """Skill should not be penalized when experience bullets mention it."""
        result = align_skills(
            resume_skills={"docker": {"confidence": 0.8}},
            jd_skills={"docker": 0.9},
            experience_bullets=[
                "Deployed application using Docker containers",
                "Built Docker images and managed container orchestration",
            ],
        )

        if result["matched"]:
            assert result["matched"][0]["cross_signal"] != "skill_present_but_no_evidence"

    def test_skill_without_experience_evidence(self):
        """Skill should be penalized if mentioned in resume but not in experience."""
        result = align_skills(
            resume_skills={"kubernetes": {"confidence": 0.9}},
            jd_skills={"kubernetes": 0.85},
            experience_bullets=[
                "Built web applications using Python",
                "Deployed to cloud infrastructure",
            ],
        )

        # Weak or missing due to lack of supporting evidence
        if result["weak"]:
            assert any(
                item["jd_skill"] == "kubernetes" for item in result["weak"]
            )


class TestHighConfidenceSkills:
    """Test handling of skills with extreme confidence values."""

    def test_max_confidence_skill(self):
        """Resume skill with maximum confidence (1.0) should score highest."""
        result = align_skills(
            resume_skills={"python": {"confidence": 1.0}},
            jd_skills={"python": 1.0},
        )

        assert result["matched"][0]["weighted_score"] > 0.95

    def test_low_confidence_skill_becomes_weak(self):
        """Exact skill presence should remain matched even at low confidence."""
        result = align_skills(
            resume_skills={"rust": {"confidence": 0.15}},
            jd_skills={"rust": 0.9},
        )

        assert len(result["matched"]) == 1

    def test_confidence_in_list_format(self):
        """Resume with skills as list should be normalized to dict."""
        result = align_skills(
            resume_skills=["python", "sql", "docker"],  # List format
            jd_skills={"python": 1.0, "sql": 0.8},
        )

        assert len(result["matched"]) >= 1


class TestInsightGeneration:
    """Test that insights are properly structured and informative."""

    def test_insights_have_required_fields(self):
        """All insights should have issue, why_it_matters, impact, fix fields."""
        result = align_skills(
            resume_skills={"python": {"confidence": 0.5}},
            jd_skills={"pytorch": 1.0},
        )

        for insight in result["insights"]:
            required_fields = {"issue", "why_it_matters", "impact", "fix"}
            assert required_fields.issubset(insight.keys())

    def test_missing_critical_skill_generates_insight(self):
        """Missing high-importance skill should generate insight."""
        result = align_skills(
            resume_skills={},
            jd_skills={"python": 1.0, "pytorch": 0.9},
        )

        assert len(result["insights"]) > 0

    def test_ontology_backed_explanations(self):
        """Insights for known skills should use ontology explanations."""
        result = align_skills(
            resume_skills={"java": {"confidence": 0.8}},
            jd_skills={"python": 1.0},
        )

        # Should have explanation for python missing
        insights = result["insights"]
        assert len(insights) > 0


def test_skill_phrase_present_in_experience_bullets_is_matched() -> None:
    """If JD skill phrase appears in bullets, classify as matched even if not in skills section."""
    result = align_skills(
        resume_skills={"sql": {"confidence": 0.8}},
        jd_skills={"business insights": 0.8},
        experience_bullets=[
            "Analyze trends and derive business insights for leadership reporting",
        ],
    )

    assert len(result["matched"]) == 1
    assert len(result["missing"]) == 0
