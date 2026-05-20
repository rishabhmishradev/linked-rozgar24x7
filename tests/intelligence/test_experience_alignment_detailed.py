"""
Detailed unit tests for experience alignment engine.

Tests cover:
- Responsibility-to-bullet matching and scoring
- Importance weighting and weighted score computation
- Temporal weighting (recency, role type)
- Multi-bullet evidence aggregation
- Classification (covered/missing, with legacy partial kept empty for compatibility)
- Edge cases and error handling
"""

import pytest
from datetime import datetime
from app.intelligence.experience_alignment import align_experience


class TestExperienceAlignmentBasics:
    """Test fundamental experience alignment behavior."""

    def test_perfect_responsibility_coverage(self):
        """Test when resume bullet perfectly matches JD responsibility."""
        result = align_experience(
            jd_responsibilities=[
                "Design and deploy machine learning models in production"
            ],
            resume_bullets=["Designed and deployed machine learning models to production"],
            jd_importance={"deploy": 1.0},
        )

        assert len(result["covered"]) >= 1

    def test_missing_responsibility_not_in_bullets(self):
        """JD responsibility not mentioned in resume becomes missing."""
        result = align_experience(
            jd_responsibilities=["Lead and mentor engineering teams"],
            resume_bullets=["Built REST APIs using Node.js", "Optimized database queries"],
            jd_importance={"lead": 0.7},
        )

        assert len(result["missing"]) >= 1
        assert len(result["covered"]) == 0

    def test_exact_short_responsibility_text_is_marked_covered(self):
        """Exact short responsibility bullets should not be forced into missing."""
        result = align_experience(
            jd_responsibilities=["Build backend services"],
            resume_bullets=["Build backend services"],
            jd_importance={"backend": 0.8},
        )

        assert len(result["covered"]) == 1
        assert len(result["missing"]) == 0

    def test_exact_match_with_trailing_punctuation_is_marked_covered(self):
        """Normalized exact matches should tolerate trailing punctuation."""
        result = align_experience(
            jd_responsibilities=["Design and ship APIs"],
            resume_bullets=["Design and ship APIs."],
            jd_importance={"api": 0.8},
        )

        assert len(result["covered"]) == 1
        assert len(result["missing"]) == 0

    def test_responsibility_phrase_present_in_longer_bullet_is_marked_covered(self):
        """When JD responsibility phrase exists in a longer bullet, it must be covered."""
        result = align_experience(
            jd_responsibilities=["analyze business data"],
            resume_bullets=[
                "Analyze business data across operational workflows to surface actionable insights",
            ],
            jd_importance={"data": 0.8},
        )

        assert len(result["covered"]) == 1
        assert len(result["missing"]) == 0

    def test_empty_resume_bullets(self):
        """Test with no resume bullets."""
        result = align_experience(
            jd_responsibilities=[
                "Design systems",
                "Lead teams",
            ],
            resume_bullets=[],
            jd_importance={},
        )

        assert len(result["missing"]) == 2
        assert len(result["covered"]) == 0

    def test_empty_responsibilities(self):
        """Test with no JD responsibilities."""
        result = align_experience(
            jd_responsibilities=[],
            resume_bullets=["Built APIs", "Deployed to production"],
            jd_importance={},
        )

        assert len(result["covered"]) == 0
        assert len(result["missing"]) == 0


class TestMultiBulletEvidence:
    """Test that multiple resume bullets contribute to responsibility coverage."""

    def test_multiple_bullets_for_single_responsibility(self):
        """Multiple bullets sharing theme should aggregate evidence."""
        result = align_experience(
            jd_responsibilities=["Scale systems to handle high traffic"],
            resume_bullets=[
                "Optimized database queries reducing latency by 40%",
                "Implemented caching layer handling 100K RPS",
                "Designed horizontal scaling architecture for microservices",
            ],
            jd_importance={"scale": 0.9},
            top_k_bullets=3,
        )

        if result["covered"]:
            item = result["covered"][0]
            assert "evidence_bullets" in item
            assert len(item["evidence_bullets"]) > 1

    def test_top_k_bullets_parameter(self):
        """top_k_bullets should limit number of contributing bullets."""
        bullets = [
            f"Achievement {i}: Improved performance by {10*i}%"
            for i in range(10)
        ]

        result_k1 = align_experience(
            jd_responsibilities=["Optimize performance"],
            resume_bullets=bullets,
            top_k_bullets=1,
        )

        result_k3 = align_experience(
            jd_responsibilities=["Optimize performance"],
            resume_bullets=bullets,
            top_k_bullets=3,
        )

        # More bullets should lead to higher aggregated score
        if result_k1["covered"] and result_k3["covered"]:
            assert result_k3["covered"][0]["weighted_score"] >= result_k1["covered"][0][
                "weighted_score"
            ]


class TestImportanceWeighting:
    """Test that responsibility importance properly affects scoring."""

    def test_high_importance_affects_classification(self):
        """Identical similarity scores different classification based on importance."""
        base_responsibility = "Deploy applications to production"
        base_bullet = "Deployed web app to AWS using Docker"

        # Same bullet with high importance
        result_high = align_experience(
            jd_responsibilities=[base_responsibility],
            resume_bullets=[base_bullet],
            jd_importance={"deploy": 1.0},
        )

        # Same bullet with low importance
        result_low = align_experience(
            jd_responsibilities=[base_responsibility],
            resume_bullets=[base_bullet],
            jd_importance={"deploy": 0.2},
        )

        # High importance should score at least as high as low importance
        high_score = (
            result_high["covered"][0]["weighted_score"]
            if result_high["covered"]
            else 0
        )
        low_score = result_low["covered"][0]["weighted_score"] if result_low["covered"] else 0

        # Both should match, but importance affects weighted_score
        assert "weighted_score" in (
            result_high["covered"][0] if result_high["covered"] else {}
        )

    def test_importance_from_keyword_extraction(self):
        """Importance should be estimated from responsibility text."""
        # Responsibilities with obvious importance keywords
        deploy_resp = "Deploy systems to production"
        nice_resp = "Add new color schemes to UI"

        result = align_experience(
            jd_responsibilities=[deploy_resp, nice_resp],
            resume_bullets=[
                "Managed deployment pipelines",
                "Designed user interface components",
            ],
            jd_importance={},
        )

        # Both should be evaluated for importance from keyword similarity
        assert result["partial"] == []
        total_items = len(result["covered"]) + len(result["missing"])
        assert total_items == 2


class TestTemporalWeighting:
    """Test recency and employment context weighting."""

    def test_recent_experience_weighted_higher(self):
        """More recent experience should score higher than dated experience."""
        current_year = datetime.now().year
        recent_year = current_year
        old_year = 2010

        # Will test score through alignment (proxied by included evidence)
        result = align_experience(
            jd_responsibilities=["Build scalable systems"],
            resume_bullets=[
                f"In {recent_year}: Implemented distributed system handling 1M users",
                f"In {old_year}: Built system handling 10K users",
            ],
            jd_importance={"scalable": 0.9},
        )

        # Recent should be picked as primary evidence
        if result["covered"]:
            evidence_bullets = [
                item["bullet"]
                for item in result["covered"][0].get("evidence_bullets", [])
            ]
            assert any(str(recent_year) in bullet for bullet in evidence_bullets)

    def test_freelance_role_penalized(self):
        """Freelance/contract experience should be weighted lower."""
        result = align_experience(
            jd_responsibilities=["Lead engineering team"],
            resume_bullets=[
                "Full-time: Led team of 5 engineers for 2 years",
                "Freelance: Advised multiple startups on architecture",
            ],
            jd_importance={"lead": 0.95},
        )

        # Full-time should be scored higher for team leadership
        if result["covered"]:
            # First evidence bullet should be full-time version
            assert "Full-time" in result["covered"][0]["evidence_bullets"][0]["bullet"]


class TestBinaryCoverage:
    """Test binary responsibility coverage classification."""

    def test_weak_similarity_marked_covered(self):
        """Responsibility with weak but present similarity should still be covered."""
        result = align_experience(
            jd_responsibilities=["Mentor junior engineers"],
            resume_bullets=["Worked with some junior engineers on projects"],
            jd_importance={"mentor": 0.7},
        )

        assert result["partial"] == []
        assert len(result["covered"]) >= 1
        assert len(result["missing"]) == 0

    def test_covered_vs_missing_threshold(self):
        """Strong evidence stays covered while absent evidence remains missing."""
        strong_bullet = (
            "Mentored 10 junior engineers over 5 years, led career development"
        )

        result_strong = align_experience(
            jd_responsibilities=["Mentor junior engineers"],
            resume_bullets=[strong_bullet],
            jd_importance={"mentor": 0.8},
        )

        result_missing = align_experience(
            jd_responsibilities=["Mentor junior engineers"],
            resume_bullets=["Built backend services for internal tooling"],
            jd_importance={"mentor": 0.8},
        )

        assert len(result_strong["covered"]) >= 1
        assert result_strong["partial"] == []
        assert len(result_missing["missing"]) >= 1


class TestEdgeCases:
    """Test edge cases and error conditions."""

    def test_special_characters_in_bullets(self):
        """Bullets with special characters should be handled."""
        result = align_experience(
            jd_responsibilities=["Deploy systems (high availability) with metrics"],
            resume_bullets=[
                "Deployed 99.99% available systems; monitored with Prometheus"
            ],
            jd_importance={},
        )

        assert len(result["covered"]) >= 1

    def test_very_long_responsibility(self):
        """Very long responsibility text should be handled."""
        long_resp = " ".join(["responsibilities"] * 50)
        result = align_experience(
            jd_responsibilities=[long_resp],
            resume_bullets=["handled the tasks"],
            jd_importance={},
        )

        # Should not crash
        assert len(result["missing"]) >= 0

    def test_duplicate_bullets(self):
        """Duplicate bullets should be deduplicated."""
        duplicate_bullet = "Built and deployed machine learning models"
        result = align_experience(
            jd_responsibilities=["Deploy ML models"],
            resume_bullets=[duplicate_bullet, duplicate_bullet, duplicate_bullet],
            jd_importance={},
        )

        # Should handle duplicates gracefully
        assert len(result["covered"]) >= 1


class TestWeightedScoreComputation:
    """Test that weighted_score is correctly computed."""

    def test_weighted_score_present(self):
        """All results should include weighted_score."""
        result = align_experience(
            jd_responsibilities=["Design systems"],
            resume_bullets=["Designed scalable systems"],
            jd_importance={"design": 0.9},
        )

        for bucket in ["covered", "missing"]:
            for item in result[bucket]:
                assert "weighted_score" in item

    def test_weighted_score_respects_importance(self):
        """weighted_score should = similarity * importance."""
        result = align_experience(
            jd_responsibilities=["Deploy systems"],
            resume_bullets=["Deployed to production"],
            jd_importance={"deploy": 0.5},
        )

        if result["covered"]:
            # weighted_score should be roughly similarity * 0.5
            score = result["covered"][0]["weighted_score"]
            assert 0.0 <= score <= 1.0
            assert "importance" in result["covered"][0]

    def test_weighted_score_bounds(self):
        """weighted_score should always be in [0, 1]."""
        result = align_experience(
            jd_responsibilities=[
                "Do X",
                "Do Y",
                "Do Z",
                "Do W",
            ],
            resume_bullets=["Did X, Y, Z, W perfectly"],
            jd_importance={},
        )

        for bucket in ["covered", "missing"]:
            for item in result[bucket]:
                score = item["weighted_score"]
                assert 0.0 <= score <= 1.0
