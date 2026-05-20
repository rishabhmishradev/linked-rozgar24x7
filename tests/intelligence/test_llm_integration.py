"""Integration tests for LLM analysis engine."""

from typing import Any, Dict

import pytest
from unittest.mock import MagicMock, patch

from app.llm_engine import (
    LLMAnalysisEngine,
    GeminiAPIClient,
    PromptBuilder,
)
from app.intelligence.resume_analysis_service import ResumeAnalysisService


class TestPromptBuilder:
    """Tests for PromptBuilder."""

    def test_build_analysis_prompt(self):
        """Test prompt construction."""
        resume_data: Dict[str, Any] = {
            "entities": {
                "experience": [
                    {
                        "role": "Software Engineer",
                        "company": "Tech Corp",
                        "duration": "2 years",
                        "bullets": ["Built API", "Optimized database"],
                    }
                ],
                "skills": ["Python", "AWS", "Docker"],
            },
            "metadata": {"years_of_experience": 5, "completeness_score": 0.85},
        }

        jd_data: Dict[str, Any] = {
            "skills_required": ["Python", "AWS"],
            "skills_optional": ["Docker"],
            "responsibilities": ["Build scalable systems", "Lead team"],
        }

        ats_analysis: Dict[str, Any] = {
            "ats_score": 0.75,
            "components": {
                "skill_score": 0.8,
                "experience_score": 0.7,
                "impact_score": 0.75,
                "format_score": 0.8,
            },
            "evidence": {
                "skill_alignment": {"matched": [], "missing": []},
                "experience_alignment": {"covered": []},
                "weak_evidence_skills": [],
            },
        }

        prompt = PromptBuilder.build_analysis_prompt(
            resume_data=resume_data,
            jd_data=jd_data,
            ats_analysis=ats_analysis,
        )

        # Verify prompt contains key sections
        assert "RESUME DATA:" in prompt
        assert "JOB DESCRIPTION DATA:" in prompt
        assert "CURRENT ATS ANALYSIS:" in prompt
        assert "REQUIRED JSON SCHEMA:" in prompt
        assert "Software Engineer" in prompt
        assert "AWS" in prompt
        assert len(prompt) > 1000  # Should be substantial

    def test_format_resume_data(self):
        """Test resume data formatting."""
        resume_data: Dict[str, Any] = {
            "entities": {
                "experience": [
                    {
                        "role": "Engineer",
                        "company": "Company",
                        "duration": "1 year",
                        "bullets": ["Built system"],
                    }
                ],
                "skills": ["Python", "AWS"],
            },
            "metadata": {"years_of_experience": 3, "completeness_score": 0.9},
        }

        formatted = PromptBuilder._format_resume_data(resume_data)  # pyright: ignore[reportPrivateUsage]

        assert "Engineer" in formatted
        assert "Company" in formatted
        assert "Python" in formatted
        assert "3 years" in formatted

    def test_schema_in_prompt(self):
        """Test that schema is included in prompt."""
        prompt = PromptBuilder.build_analysis_prompt({}, {}, {})
        assert "bullet_improvements" in prompt
        assert "skill_suggestions" in prompt
        assert "gap_explanations" in prompt
        assert "projected_score_after_fixes" not in prompt


class TestGeminiAPIClient:
    """Tests for GeminiAPIClient."""

    def test_client_initialization(self):
        """Test client initialization with API key."""
        with patch.dict("os.environ", {"GOOGLE_API_KEY": "test-key"}):
            # This would fail without the actual library, so we skip
            try:
                client = GeminiAPIClient(api_key="test-key")
                assert client.api_key == "test-key"
            except ImportError:
                # Skip if google-genai not installed
                pytest.skip("google-genai not installed")

    def test_missing_api_key(self):
        """Test error when API key is missing."""
        with patch.dict("os.environ", {}, clear=True):
            try:
                with pytest.raises(ValueError, match="GOOGLE_API_KEY"):
                    GeminiAPIClient()
            except ImportError:
                pytest.skip("google-genai not installed")

    def test_extract_json_from_markdown(self):
        """Test JSON extraction from markdown code blocks."""
        text = """
        Here's the analysis:
        ```json
        {"key": "value", "number": 123}
        ```
        End of analysis.
        """

        result = GeminiAPIClient._extract_json(text)  # pyright: ignore[reportPrivateUsage]
        assert result == {"key": "value", "number": 123}

    def test_extract_json_raw(self):
        """Test JSON extraction from raw text."""
        text = '{"key": "value", "number": 123}'
        result = GeminiAPIClient._extract_json(text)  # pyright: ignore[reportPrivateUsage]
        assert result == {"key": "value", "number": 123}

    def test_extract_json_invalid(self):
        """Test handling of invalid JSON."""
        text = "This is not JSON"
        result = GeminiAPIClient._extract_json(text)  # pyright: ignore[reportPrivateUsage]
        assert result is None

    def test_validate_schema_success(self):
        """Test schema validation success."""
        data: Dict[str, Any] = {
            "bullet_improvements": [],
            "skill_suggestions": [],
            "gap_explanations": [],
        }

        assert GeminiAPIClient._validate_schema(data) is True  # pyright: ignore[reportPrivateUsage]

    def test_validate_schema_missing_keys(self):
        """Test schema validation with missing keys."""
        data: Dict[str, Any] = {}  # Missing required keys

        with pytest.raises(ValueError, match="Missing required keys"):
            GeminiAPIClient._validate_schema(data)  # pyright: ignore[reportPrivateUsage]

    def test_validate_schema_invalid_types(self):
        """Test schema validation with invalid types."""
        # bullet_improvements must be list
        data: Dict[str, Any] = {
            "bullet_improvements": "not a list",
            "skill_suggestions": [],
            "gap_explanations": [],
        }

        with pytest.raises(ValueError, match="must be a list"):
            GeminiAPIClient._validate_schema(data)  # pyright: ignore[reportPrivateUsage]

    def test_validate_schema_missing_list_key(self):
        """Test schema validation when required list key is missing."""
        data: Dict[str, Any] = {
            "bullet_improvements": [],
            "skill_suggestions": [],
        }

        with pytest.raises(ValueError, match="Missing required keys"):
            GeminiAPIClient._validate_schema(data)  # pyright: ignore[reportPrivateUsage]


class TestLLMAnalysisEngine:
    """Tests for LLMAnalysisEngine."""

    @pytest.fixture
    def mock_client(self):
        """Create mock Gemini client."""
        client = MagicMock(spec=GeminiAPIClient)
        client.analyze_resume.return_value = {
            "bullet_improvements": [
                {
                    "original": "Built system",
                    "improved": "Developed scalable system serving 1M users",
                    "reason": "Added stronger action verb and measurable impact",
                }
            ],
            "skill_suggestions": [
                {
                    "skill": "Kubernetes",
                    "reason": "Frequently required for production ML deployment roles",
                }
            ],
            "gap_explanations": [
                {
                    "gap": "Limited evidence of team leadership",
                    "fix": "Add one bullet showing mentoring or technical leadership impact",
                }
            ],
        }
        return client

    def test_get_quick_tips_low_score(self, mock_client: Any):
        """Test quick tips for low ATS score."""
        engine = LLMAnalysisEngine(client=mock_client)

        ats_analysis: Dict[str, Any] = {
            "ats_score": 0.55,
            "components": {
                "skill_score": 0.5,
                "experience_score": 0.6,
                "impact_score": 0.5,
                "format_score": 0.7,
            },
        }

        tips = engine.get_quick_tips(ats_analysis)

        assert len(tips) > 0
        assert any("keywords" in tip.lower() for tip in tips)
        assert any("ATS screening" in tip for tip in tips)

    def test_get_quick_tips_good_score(self, mock_client: Any):
        """Test quick tips for good ATS score."""
        engine = LLMAnalysisEngine(client=mock_client)

        ats_analysis: Dict[str, Any] = {
            "ats_score": 0.8,
            "components": {
                "skill_score": 0.8,
                "experience_score": 0.8,
                "impact_score": 0.8,
                "format_score": 0.8,
            },
        }

        tips = engine.get_quick_tips(ats_analysis)
        assert len(tips) > 0


class TestResumeAnalysisService:
    """Tests for ResumeAnalysisService."""

    def test_service_initialization(self):
        """Test service initialization."""
        try:
            service = ResumeAnalysisService(gemini_api_key="test-key")
            assert service.parser is not None
            assert service.llm_engine is not None
        except ImportError:
            pytest.skip("google-genai not installed")

    def test_get_score_summary_excellent(self):
        """Test score summary for excellent score."""
        try:
            service = ResumeAnalysisService(gemini_api_key="test-key")
        except ImportError:
            pytest.skip("google-genai not installed")
            return

        ats_analysis: Dict[str, Any] = {
            "ats_score": 0.90,
            "components": {
                "skill_score": 0.9,
                "experience_score": 0.85,
                "impact_score": 0.95,
                "format_score": 0.9,
            },
        }

        summary = service.get_score_summary(ats_analysis)

        assert "EXCELLENT" in summary["interpretation"]
        assert summary["weakest_area"]["name"] == "experience_score"
        assert len(summary["next_steps"]) >= 3

    def test_get_score_summary_poor(self):
        """Test score summary for poor score."""
        try:
            service = ResumeAnalysisService(gemini_api_key="test-key")
        except ImportError:
            pytest.skip("google-genai not installed")
            return

        ats_analysis: Dict[str, Any] = {
            "ats_score": 0.45,
            "components": {
                "skill_score": 0.4,
                "experience_score": 0.5,
                "impact_score": 0.4,
                "format_score": 0.5,
            },
        }

        summary = service.get_score_summary(ats_analysis)

        assert "POOR" in summary["interpretation"]
        assert "rework" in summary["recommended_action"].lower()


class TestIntegration:
    """Integration tests."""

    def test_prompt_to_response_flow(self):
        """Test the flow from prompt building to response validation."""
        # Create minimal test data
        resume_data: Dict[str, Any] = {
            "entities": {"experience": [], "skills": ["Python"]},
            "metadata": {"years_of_experience": 1},
        }
        jd_data: Dict[str, Any] = {
            "skills_required": ["Python"],
            "skills_optional": [],
            "responsibilities": ["Write code"],
        }
        ats_analysis: Dict[str, Any] = {
            "ats_score": 0.5,
            "components": {
                "skill_score": 0.5,
                "experience_score": 0.5,
                "impact_score": 0.5,
                "format_score": 0.5,
            },
            "evidence": {
                "skill_alignment": {"matched": [], "missing": []},
                "experience_alignment": {"covered": []},
                "weak_evidence_skills": [],
            },
        }

        # Build prompt
        prompt = PromptBuilder.build_analysis_prompt(
            resume_data, jd_data, ats_analysis
        )
        assert len(prompt) > 500

        # Create mock response
        mock_response: Dict[str, Any] = {
            "bullet_improvements": [],
            "skill_suggestions": [],
            "gap_explanations": [],
        }

        # Validate response
        assert GeminiAPIClient._validate_schema(mock_response) is True  # pyright: ignore[reportPrivateUsage]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
