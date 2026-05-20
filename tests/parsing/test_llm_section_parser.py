from __future__ import annotations

from typing import Any, Dict, List

from app.llm_engine.base_client import BaseLLMClient
import app.parsing.llm_section_parser as llm_section_parser_module
from app.parsing.llm_section_parser import ResumeSectionLLMParser


class FakeLLMClient(BaseLLMClient):
    def __init__(self, responses: List[str]) -> None:
        self._responses = list(responses)

    def generate_text(self, prompt: str) -> str:
        if not self._responses:
            return "{}"
        return self._responses.pop(0)

    def analyze_resume(
        self,
        prompt: str,
        max_retries: int = 3,
        required_keys: set[str] | None = None,
        defaults: Dict[str, Any] | None = None,
        key_types: Dict[str, type] | None = None,
    ) -> Dict[str, Any]:
        return defaults or {}


class FailingLLMClient(BaseLLMClient):
    def generate_text(self, prompt: str) -> str:
        raise RuntimeError(
            "503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand.', 'status': 'UNAVAILABLE'}}"
        )

    def analyze_resume(
        self,
        prompt: str,
        max_retries: int = 3,
        required_keys: set[str] | None = None,
        defaults: Dict[str, Any] | None = None,
        key_types: Dict[str, type] | None = None,
    ) -> Dict[str, Any]:
        raise RuntimeError(
            "503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand.', 'status': 'UNAVAILABLE'}}"
        )


def test_parser_defaults_to_claude_with_parsing_specific_env(monkeypatch: Any) -> None:
    captured: Dict[str, Any] = {}

    class FakeClaudeClient:
        def __init__(self, api_key: str | None = None, model_name: str | None = None) -> None:
            captured["api_key"] = api_key
            captured["model_name"] = model_name
            self.generation_config = {"temperature": 0.3, "max_tokens": 1000}

        def generate_text(self, prompt: str) -> str:
            return '{"experience":[]}'

        def analyze_resume(
            self,
            prompt: str,
            max_retries: int = 3,
            required_keys: set[str] | None = None,
            defaults: Dict[str, Any] | None = None,
            key_types: Dict[str, type] | None = None,
        ) -> Dict[str, Any]:
            return defaults or {}

    monkeypatch.setenv("PARSING_ANTHROPIC_API_KEY", "parsing-test-key")
    monkeypatch.setenv("PARSING_CLAUDE_MODEL", "claude-sonnet-4-6")
    monkeypatch.setattr(llm_section_parser_module, "ClaudeSonnetClient", FakeClaudeClient)

    parser = ResumeSectionLLMParser(client=None, max_retries=1)

    assert parser.enabled is True
    assert captured == {
        "api_key": "parsing-test-key",
        "model_name": "claude-sonnet-4-6",
    }
    assert parser.client is not None
    assert parser.client.generation_config["temperature"] == 0


def test_experience_retry_when_count_too_low() -> None:
    responses = [
        # experience attempt 1 (invalid count)
        '{"experience":[{"job_title":"Engineer","company":"Acme Corp","start_date":"2020","end_date":"2022","description":["Built APIs"]}]}',
        # experience attempt 2 (valid)
        '{"experience":[{"job_title":"Engineer","company":"Acme Corp","start_date":"2020","end_date":"2022","description":["Built APIs"]},{"job_title":"Senior Engineer","company":"Beta Inc","start_date":"2022","end_date":"Present","description":["Led migration"]}]}',
        # education
        '{"education":[]}',
        # projects
        '{"projects":[]}',
        # certifications
        '{"certifications":[]}',
    ]
    parser = ResumeSectionLLMParser(client=FakeLLMClient(responses), max_retries=3)

    sections = {
        "experience": "Engineer | Acme Corp\n2020 - 2022\nSenior Engineer | Beta Inc\n2022 - Present",
        "education": "",
        "projects": "",
        "certifications": "",
    }

    parsed, status = parser.parse_sections(sections)

    assert status["experience"].valid is True
    assert status["experience"].attempts == 2
    assert len(parsed["experience"]) == 2
    assert parsed["experience"][0]["company"] == "Acme Corp"
    assert parsed["experience"][1]["company"] == "Beta Inc"


def test_null_only_entries_are_removed() -> None:
    responses = [
        '{"education":[{"degree":null,"institution":null,"start_date":null,"end_date":null,"grade":null},{"degree":"B.Tech","institution":"State University","start_date":"2016","end_date":"2020","grade":"8.8 CGPA"}]}',
    ]
    parser = ResumeSectionLLMParser(client=FakeLLMClient(responses), max_retries=1)

    parsed, status = parser.parse_sections(
        {
            "experience": "",
            "education": "B.Tech, State University, 2016 - 2020, 8.8 CGPA",
            "projects": "",
            "certifications": "",
        }
    )

    assert status["education"].valid is True
    assert len(parsed["education"]) == 1
    assert parsed["education"][0]["degree"] == "B.Tech"


def test_hallucinated_text_is_nulled() -> None:
    responses = [
        '{"experience":[{"job_title":"Engineer","company":"Imaginary Corp","start_date":"2020","end_date":"2022","description":["Built APIs"]}]}',
        '{"education":[]}',
        '{"projects":[]}',
        '{"certifications":[]}',
    ]
    parser = ResumeSectionLLMParser(client=FakeLLMClient(responses), max_retries=1)

    parsed, status = parser.parse_sections(
        {
            "experience": "Engineer | Acme Corp\n2020 - 2022\n- Built APIs",
            "education": "",
            "projects": "",
            "certifications": "",
        }
    )

    assert status["experience"].valid is True
    assert len(parsed["experience"]) == 1
    assert parsed["experience"][0]["company"] is None


def test_anti_merge_detects_embedded_job_header_when_count_signal_is_weak() -> None:
    responses = [
        '{"experience":[{"job_title":"Software Engineer","company":"Acme Technologies","start_date":"2020","end_date":null,"description":["Built APIs and services.","Senior Engineer | Beta Systems | 2022"]}]}',
        '{"experience":[{"job_title":"Software Engineer","company":"Acme Technologies","start_date":"2020","end_date":null,"description":["Built APIs and services."]},{"job_title":"Senior Engineer","company":"Beta Systems","start_date":"2022","end_date":null,"description":["Led platform modernization."]}]}',
    ]
    parser = ResumeSectionLLMParser(client=FakeLLMClient(responses), max_retries=2)

    # This source intentionally uses single years and no pipe/at separators,
    # so expected-min counting is weak; anti-merge detection must trigger retry.
    source_experience = (
        "Software Engineer\n"
        "Acme Technologies\n"
        "2020\n"
        "- Built APIs and services.\n"
        "Senior Engineer\n"
        "Beta Systems\n"
        "2022\n"
        "- Led platform modernization."
    )

    parsed, status = parser.parse_sections(
        {
            "experience": source_experience,
            "education": "",
            "projects": "",
            "certifications": "",
        }
    )

    assert status["experience"].valid is True
    assert status["experience"].attempts == 2
    assert len(parsed["experience"]) == 2
    assert parsed["experience"][0]["company"] == "Acme Technologies"
    assert parsed["experience"][1]["company"] == "Beta Systems"


def test_global_503_short_circuits_remaining_sections() -> None:
    parser = ResumeSectionLLMParser(client=FailingLLMClient(), max_retries=3)

    parsed, status = parser.parse_sections(
        {
            "experience": "Engineer | Acme Corp\n2020 - 2022\n- Built APIs",
            "education": "B.Tech | State University\n2016 - 2020",
            "projects": "Project Alpha | Python\n- Built feature",
            "certifications": "AWS Certified Cloud Practitioner",
        }
    )

    assert parsed["experience"] == []
    assert status["experience"].attempts == 1
    assert status["experience"].valid is False
    assert any("llm_call_failed" in issue for issue in status["experience"].issues)

    for section in ("education", "projects", "certifications"):
        assert parsed[section] == []
        assert status[section].attempts == 0
        assert status[section].valid is False
        assert any(
            "llm_skipped_due_to_global_unavailable" in issue
            for issue in status[section].issues
        )
