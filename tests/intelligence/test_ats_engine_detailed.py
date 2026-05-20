"""
Detailed unit tests for ATS scoring engine.

Tests cover:
- Component score calculation (skill, experience, impact, keyword, format)
- Penalty computation and scaling
- Bounded sigmoid normalization
- Module confidence output
- Aggregation formula and weights
- Edge cases
"""

import pytest
from datetime import date
from typing import Any

from app.intelligence.ats_engine import (
    _BULLET_QUANT_REGEX,
    _compute_raw_score,
    _extract_experience_years,
    _impact_score_details,
    _is_candidate_impact_bullet,
    _normalize_action_verb_text,
    compute_ats_score,
    normalized_visible_component_score_result,
)


class TestATSComponentScores:
    """Test individual component score calculations."""

    def test_skill_score_from_matched_and_weak(self):
        """Skill score should aggregate matched and weak skills."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [
                    {
                        "jd_importance": 1.0,
                        "weighted_score": 0.9,
                        "cross_signal": "ok",
                    }
                ],
                "weak": [
                    {"jd_importance": 0.8, "weighted_score": 0.5, "cross_signal": "ok"}
                ],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        assert "skill_score" in result["components"]
        assert 0.0 <= result["components"]["skill_score"] <= 1.0

    def test_experience_score_from_coverage(self):
        """Experience score should treat legacy partial items as covered evidence."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [{"similarity": 0.9}],
                "partial": [{"similarity": 0.6}],
                "missing": [{"similarity": 0.1}],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        exp_score = result["components"]["experience_score"]
        # Legacy partial evidence is now folded into covered experience.
        assert exp_score == pytest.approx(0.61, abs=0.05)

    def test_impact_score_from_bullet_quality(self):
        """Impact score based on action verbs, numbers, results in bullets."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [
                    {
                        "bullets": [
                            "Improved performance by 40%",
                            "Deployed to production",
                            "Reduced costs by $500K",
                        ]
                    }
                ],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        impact_score = result["components"]["impact_score"]
        assert impact_score > 0.5  # Should be decent with numbers and action verbs

    def test_impact_score_uses_diminishing_returns_for_percent_saturation(self):
        """Impact score should not hit unrealistic ceilings when every bullet is overloaded with % metrics."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [
                    {
                        "bullets": [
                            "Improved throughput by 10% and reduced cost by 12% while increasing uptime by 8%",
                            "Optimized workflow by 14% and boosted output by 16% with 11% faster delivery",
                            "Enhanced reporting by 9% and raised adoption by 13% through 7% better usability",
                            "Increased conversion by 15% and engagement by 17% with 6% lower churn",
                        ]
                    }
                ],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        impact_score = result["components"]["impact_score"]
        assert impact_score < 0.95

    def test_action_verb_normalization_maps_common_variants(self):
        """Common past-tense action verbs should normalize before scoring."""
        assert _normalize_action_verb_text("Analyzed customer feedback") == "analyze customer feedback"
        assert _normalize_action_verb_text("Developed an internal tool") == "build an internal tool"
        assert _normalize_action_verb_text("Presented roadmap updates") == "communicate roadmap updates"
        assert _normalize_action_verb_text("Managed release timelines") == "manage release timelines"

    def test_candidate_impact_bullet_accepts_business_and_tool_signals(self):
        """Impact candidate filter should retain useful bullets beyond strict quant/action-only patterns."""
        assert _is_candidate_impact_bullet("Built forecasting model for demand planning")
        assert _is_candidate_impact_bullet("Improved onboarding flow for new users")
        assert _is_candidate_impact_bullet("Created Tableau dashboard for weekly reporting")
        assert _is_candidate_impact_bullet("Delivered insights to stakeholders on regional trends")
        assert _is_candidate_impact_bullet("Analyzed 100+ users across 25+ countries")
        assert not _is_candidate_impact_bullet("2019 - Present")

    @pytest.mark.parametrize(
        "sample",
        [
            "25+",
            "100+ users",
            "500+ customers",
            "20-point",
            "30+ frame",
            "25+ countries",
            "3 months",
            "2 years",
        ],
    )
    def test_quant_regex_captures_expanded_patterns(self, sample: str):
        """Expanded quant regex should catch plus-sign and time/scale expressions."""
        assert _BULLET_QUANT_REGEX.search(sample)

    def test_result_phrase_detection_boosts_result_score(self):
        """Result-linking phrases should trigger strong result detection in impact scoring."""
        result = compute_ats_score(
            skill_alignment={"matched": [], "weak": [], "missing": [], "insights": []},
            experience_alignment={"covered": [], "partial": [], "missing": [], "insights": []},
            resume_entities={
                "experience": [
                    {"bullets": ["Built SQL dashboard leading to faster executive decisions"]}
                ],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.9,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={"skills_required": [], "skills_optional": []},
        )

        impact_debug = result.get("evidence", {}).get("impact_debug", [])
        assert impact_debug
        assert impact_debug[0]["result_score"] == pytest.approx(1.0, abs=1e-6)

    def test_implicit_result_indicator_and_business_complexity_are_scored(self):
        """Implicit result verbs and business/data complexity markers should contribute to impact evidence."""
        result = compute_ats_score(
            skill_alignment={"matched": [], "weak": [], "missing": [], "insights": []},
            experience_alignment={"covered": [], "partial": [], "missing": [], "insights": []},
            resume_entities={
                "experience": [
                    {
                        "bullets": [
                            "Enhanced reporting with Tableau and Power BI for stakeholders"
                        ]
                    }
                ],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.9,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={"skills_required": [], "skills_optional": []},
        )

        impact_debug = result.get("evidence", {}).get("impact_debug", [])
        assert impact_debug
        assert impact_debug[0]["result_score"] >= 0.75
        assert impact_debug[0]["complexity_score"] >= 0.75

    def test_normalized_visible_component_score_prefers_displayed_sections(self):
        """Custom-JD normalization should follow the four visible section scores, not hidden gates."""
        normalized = normalized_visible_component_score_result(
            {
                "score": 41,
                "ats_score": 0.41,
                "visible_component_score": 0.41,
                "decision": "FAIL",
                "components": {
                    "skill_score": 0.97,
                    "experience_score": 0.95,
                    "impact_score": 0.72,
                    "format_score": 0.96,
                },
            }
        )

        assert normalized["ats_score"] == pytest.approx(0.9, abs=1e-6)
        assert normalized["score"] == 90
        assert normalized["decision"] == "PASS"

    def test_weighted_impact_aggregation_limits_low_bullet_drag(self):
        """Top-scoring bullets should carry more weight than weak-but-valid bullets."""
        details = _impact_score_details(
            {
                "experience": [
                    {
                        "bullets": [
                            "Built Python analytics pipeline resulting in 30% faster reporting",
                            "Created Excel report for weekly updates",
                        ]
                    }
                ]
            },
            {},
        )
        score = float(details.get("score", 0.0) or 0.0)

        # Strong bullet should dominate over a weaker, complexity-only bullet.
        assert score > 0.65

    def test_impact_floor_applies_for_tool_plus_metric_signal(self):
        """Tool + metric bullets should receive the fallback impact floor."""
        details = _impact_score_details(
            {
                "experience": [
                    {
                        "bullets": [
                            "Built SQL dashboard for 100+ users",
                        ]
                    }
                ]
            },
            {},
        )

        impact_debug = details.get("impact_debug", [])
        assert impact_debug
        assert impact_debug[0]["quant_score"] == pytest.approx(1.0, abs=1e-6)
        assert impact_debug[0]["complexity_score"] >= 0.75
        assert impact_debug[0]["final_score"] >= 0.6

    def test_impact_floor_applies_for_action_plus_result_signal(self):
        """Action + result bullets should not score below the minimum floor."""
        details = _impact_score_details(
            {
                "experience": [
                    {
                        "bullets": [
                            "Analyzed customer churn and improved retention planning",
                        ]
                    }
                ]
            },
            {},
        )

        impact_debug = details.get("impact_debug", [])
        assert impact_debug
        assert impact_debug[0]["action_score"] == pytest.approx(1.0, abs=1e-6)
        assert impact_debug[0]["result_score"] >= 0.75
        assert impact_debug[0]["final_score"] >= 0.6

    def test_impact_debug_exposes_universal_dimensions(self):
        """Impact debug should include the new generic dimensions while preserving legacy keys."""
        details = _impact_score_details(
            {
                "experience": [
                    {
                        "bullets": [
                            "Led cross-functional rollout across 5 teams in 2 countries, delivering the program 3 weeks early",
                        ]
                    }
                ]
            },
            {},
        )

        impact_debug = details.get("impact_debug", [])
        assert impact_debug
        bullet_debug = impact_debug[0]
        assert "action_clarity" in bullet_debug
        assert "quantified_evidence" in bullet_debug
        assert "result_outcome" in bullet_debug
        assert "scope_scale" in bullet_debug
        assert "complexity_context" in bullet_debug
        assert "ownership_leadership" in bullet_debug
        assert "tool_process_method_usage" in bullet_debug
        assert "final_bullet_impact_score" in bullet_debug
        assert "reason" in bullet_debug
        assert "action_score" in bullet_debug
        assert "quant_score" in bullet_debug

    @pytest.mark.parametrize(
        ("role_name", "bullet"),
        [
            (
                "software engineer",
                "Built and launched 3 internal APIs used by 10+ services, reducing latency by 35%.",
            ),
            (
                "data analyst",
                "Analyzed 50K+ customer records in SQL and Tableau dashboards, improving reporting accuracy by 18%.",
            ),
            (
                "machine learning engineer",
                "Developed a model evaluation pipeline that improved precision by 12% across 4 experiments.",
            ),
            (
                "sales executive",
                "Exceeded quarterly revenue target by 22% by converting 35+ enterprise leads into signed clients.",
            ),
            (
                "marketing intern",
                "Executed a social media campaign reaching 25K+ users, increasing engagement by 30%.",
            ),
            (
                "hr executive",
                "Coordinated a hiring drive across 3 campuses, reducing time-to-hire by 20 days.",
            ),
            (
                "finance analyst",
                "Prepared budget variance reports for 12 business units, identifying $250K in cost savings.",
            ),
            (
                "teacher",
                "Designed lesson plans and trained 120+ students, improving pass rates by 15%.",
            ),
            (
                "project manager",
                "Led cross-functional rollout across 5 teams and 2 countries, delivering the program 3 weeks early.",
            ),
            (
                "student project",
                "Built a final-year project using Python and survey data from 100+ respondents, achieving 92% accuracy.",
            ),
        ],
    )
    def test_impact_scoring_generalizes_across_resume_types(self, role_name: str, bullet: str):
        """Universal impact scoring should reward strong bullets across job families."""
        details = _impact_score_details(
            {"experience": [{"bullets": [bullet]}]},
            {},
        )

        impact_debug = details.get("impact_debug", [])
        assert impact_debug, role_name
        bullet_debug = impact_debug[0]
        assert _is_candidate_impact_bullet(bullet), role_name
        assert bullet_debug["final_bullet_impact_score"] >= 0.6, role_name
        assert bullet_debug["action_clarity"] >= 0.65, role_name
        assert bullet_debug["reason"], role_name


def test_extract_experience_years_uses_structured_duration_only() -> None:
    """Duration parsing should ignore noisy raw text and use structured MM/YYYY ranges only."""
    experience = [
        {"duration": "01/2024 - Present", "title": "Data Analyst Intern"},
        {"duration": "06/2023 - 12/2023", "title": "Research Intern"},
        {"duration": "invalid-duration", "title": "Ignore Me"},
    ]

    # Raw text contains inflated random years and should not affect output.
    years = _extract_experience_years(
        "Worked across 2010 2011 2012 2020 2025 in many projects",
        resume_experience=experience,
        as_of=date(2024, 12, 1),
    )

    assert 0.8 <= years <= 2.0

    def test_format_score_from_completeness_and_confidence(self):
        """Format score from resume completeness and parsing confidence."""
        result_good = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.95,
                "parsing_confidence": 0.95,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        result_poor = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.50,
                "parsing_confidence": 0.60,
                "quality_warnings": ["Missing sections", "Poor formatting"],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        good_format = result_good["components"]["format_score"]
        poor_format = result_poor["components"]["format_score"]

        assert good_format > poor_format

    def test_keyword_score_from_jd_overlap(self):
        """Keyword score from matching resume keywords to JD context."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": ["python", "kubernetes", "docker"],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": ["python", "kubernetes"],
                "skills_optional": ["docker", "terraform"],
                "tools": ["git"],
            },
        )

        keyword_score = result["components"]["keyword_score"]
        assert keyword_score > 0.0


class TestPenalties:
    """Test penalty computation and application."""

    def test_critical_missing_penalty_applied(self):
        """Missing high-importance skills should apply penalty."""
        result_no_missing = compute_ats_score(
            skill_alignment={
                "matched": [
                    {"jd_importance": 1.0, "weighted_score": 0.8, "cross_signal": "ok"}
                ],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        result_with_missing = compute_ats_score(
            skill_alignment={
                "matched": [
                    {"jd_importance": 1.0, "weighted_score": 0.8, "cross_signal": "ok"}
                ],
                "weak": [],
                "missing": [{"jd_importance": 0.9, "impact": "high"}],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        # Missing skills should lower score
        score_no_missing = result_no_missing["ats_score"]
        score_with_missing = result_with_missing["ats_score"]

        assert score_with_missing <= score_no_missing

    def test_penalty_factor_scales_with_importance(self):
        """Penalty should scale with average importance of missing skills."""
        # High importance missing
        result_high_importance = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [
                    {"jd_importance": 1.0, "impact": "high"},
                    {"jd_importance": 0.95, "impact": "high"},
                ],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        # Low importance missing
        result_low_importance = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [
                    {"jd_importance": 0.3, "impact": "low"},
                    {"jd_importance": 0.2, "impact": "low"},
                ],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        # High importance gaps should apply bigger penalty
        high_penalty = result_high_importance["penalties"].get("penalty_factor", 1.0)
        low_penalty = result_low_importance["penalties"].get("penalty_factor", 1.0)

        assert high_penalty <= low_penalty


class TestModuleConfidence:
    """Test confidence scores for each module."""

    def test_module_confidence_present(self):
        """Output should include module_confidence."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        assert "module_confidence" in result

    def test_skill_confidence_from_match_ratio(self):
        """Skill confidence should reflect matched/weak ratio."""
        result_high = compute_ats_score(
            skill_alignment={
                "matched": [
                    {
                        "jd_importance": 1.0,
                        "weighted_score": 0.9,
                        "cross_signal": "ok",
                    }
                ] * 5,
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        result_low = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [{"jd_importance": 1.0, "impact": "high"}] * 5,
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        high_skill_conf = result_high["module_confidence"]["skill_alignment_confidence"]
        low_skill_conf = result_low["module_confidence"]["skill_alignment_confidence"]

        assert high_skill_conf > low_skill_conf

    def test_experience_confidence_from_coverage(self):
        """Experience confidence should reflect coverage ratio."""
        result_covered = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [{"similarity": 0.9}] * 3,
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        assert "experience_alignment_confidence" in result_covered["module_confidence"]


class TestATSScoreAggregation:
    """Test aggregation of components into final ATS score."""

    def test_jd_raw_score_is_average_of_four_visible_components(self):
        """JD raw aggregation should use only skill, experience, impact, and format."""
        result = _compute_raw_score(
            skill_score=0.9,
            experience_score=0.7,
            impact_score=0.5,
            format_score=0.3,
            keyword_score=1.0,
            language_quality_score=1.0,
        )

        assert result.ats_raw == pytest.approx((0.9 + 0.7 + 0.5 + 0.3) / 4.0, abs=1e-9)

    def test_ats_score_bounds(self):
        """Final ATS score should be in [0, 1]."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.8,
                "parsing_confidence": 0.9,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        assert 0.0 <= result["ats_score"] <= 1.0
        assert 0 <= int(result["score"]) <= 100
        assert 0.0 <= float(result["percentile"]) <= 100.0

    def test_perfect_match_high_score(self):
        """Perfect match of skills and experience should give high score."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [
                    {
                        "jd_importance": 1.0,
                        "weighted_score": 0.99,
                        "cross_signal": "ok",
                    }
                ] * 5,
                "weak": [],
                "missing": [],
                "insights": [],
            },
            experience_alignment={
                "covered": [{"similarity": 0.95}] * 5,
                "partial": [],
                "missing": [],
                "insights": [],
            },
            resume_entities={
                "experience": [
                    {
                        "bullets": [
                            "Led team of 10, reduced costs by 50%",
                            "Deployed system handling 1M users",
                        ]
                    }
                ],
                "keywords": ["python", "kubernetes", "docker"],
            },
            resume_metadata={
                "completeness_score": 0.95,
                "parsing_confidence": 0.95,
                "quality_warnings": [],
            },
            jd_context={
                "skills_required": ["python", "kubernetes"],
                "skills_optional": ["docker"],
            },
        )

        assert result["ats_score"] > 0.70

    def test_poor_match_low_score(self):
        """Poor match of skills and experience should give low score."""
        result = compute_ats_score(
            skill_alignment={
                "matched": [],
                "weak": [],
                "missing": [
                    {"jd_importance": 1.0, "impact": "high"},
                    {"jd_importance": 0.95, "impact": "high"},
                ] * 3,
                "insights": [],
            },
            experience_alignment={
                "covered": [],
                "partial": [],
                "missing": [{"similarity": 0.1}] * 4,
                "insights": [],
            },
            resume_entities={
                "experience": [],
                "keywords": [],
            },
            resume_metadata={
                "completeness_score": 0.40,
                "parsing_confidence": 0.50,
                "quality_warnings": ["Major issues"],
            },
            jd_context={
                "skills_required": [],
                "skills_optional": [],
            },
        )

        assert result["ats_score"] <= 0.35


def test_ats_score_is_deterministic_for_same_inputs() -> None:
    """Repeated evaluations of identical inputs should produce identical outputs."""
    common_kwargs = {
        "skill_alignment": {
            "matched": [
                {
                    "jd_importance": 0.95,
                    "weighted_score": 0.88,
                    "cross_signal": "experience_evidence_ok",
                    "jd_skill": "python",
                },
                {
                    "jd_importance": 0.85,
                    "weighted_score": 0.78,
                    "cross_signal": "experience_evidence_ok",
                    "jd_skill": "sql",
                },
            ],
            "weak": [],
            "missing": [],
            "insights": [],
        },
        "experience_alignment": {
            "covered": [{"similarity": 0.86}, {"similarity": 0.79}],
            "partial": [{"similarity": 0.57}],
            "missing": [],
            "insights": [],
        },
        "resume_entities": {
            "experience": [{"bullets": ["Built backend services", "Reduced latency by 30%"]}],
            "keywords": ["python", "sql", "docker"],
            "skills": {"python": {"confidence": 0.9}, "sql": {"confidence": 0.85}},
        },
        "resume_metadata": {
            "completeness_score": 0.9,
            "parsing_confidence": 0.92,
            "quality_warnings": [],
        },
        "jd_context": {
            "skills_required": ["python", "sql"],
            "skills_optional": ["docker"],
            "responsibilities": ["Build backend services", "Optimize query performance"],
            "raw": "Need 4+ years experience building backend services and SQL-heavy systems.",
        },
    }

    first = compute_ats_score(**common_kwargs)
    second = compute_ats_score(**common_kwargs)
    third = compute_ats_score(**common_kwargs)

    assert first["ats_score"] == second["ats_score"] == third["ats_score"]
    assert first["decision"] == second["decision"] == third["decision"]
    assert first["score"] == second["score"] == third["score"]


def test_fail_decision_is_confidence_capped() -> None:
    """Hard-fail decisions should not report high confidence."""
    result = compute_ats_score(
        skill_alignment={
            "matched": [],
            "weak": [],
            "missing": [
                {"jd_importance": 0.95, "impact": "high", "jd_skill": "python"},
                {"jd_importance": 0.9, "impact": "high", "jd_skill": "kubernetes"},
            ],
            "insights": [],
        },
        experience_alignment={
            "covered": [],
            "partial": [],
            "missing": [{"similarity": 0.1}],
            "insights": [],
        },
        resume_entities={
            "experience": [],
            "skills": {},
            "keywords": [],
        },
        resume_metadata={
            "completeness_score": 0.45,
            "parsing_confidence": 0.62,
            "quality_warnings": ["Skills section not detected."],
        },
        jd_context={
            "skills_required": ["python", "kubernetes"],
            "skills_optional": ["docker"],
            "raw": "Senior role requiring 6+ years and strong backend and cloud skills.",
            "responsibilities": ["Design and deploy cloud services"],
        },
    )

    assert result["decision"] == "FAIL"
    assert float(result["confidence"]) <= 0.40
