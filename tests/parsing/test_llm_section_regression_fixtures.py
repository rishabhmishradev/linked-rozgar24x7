from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from app.llm_engine.base_client import BaseLLMClient
from app.parsing.llm_section_parser import ResumeSectionLLMParser
from app.parsing.section_detector import detect_sections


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


def _read_fixture(name: str) -> str:
    fixture = Path(__file__).parent / "fixtures" / name
    return fixture.read_text(encoding="utf-8")


def test_regression_diana_style_multi_entry_preserved() -> None:
    text = _read_fixture("problematic_multi_entry_experience_diana_style.txt")
    sections = detect_sections(text)
    exp_text = sections.get("experience", "")

    responses = [
        '{"experience":[{"job_title":"Assistant Vice President","company":"OCBC Bank","start_date":"Feb 2023","end_date":"Present","description":["Led quarterly strategic initiatives with cross-functional teams."]}]}',
        '{"experience":[{"job_title":"Assistant Vice President","company":"OCBC Bank","start_date":"Feb 2023","end_date":"Present","description":["Led quarterly strategic initiatives with cross-functional teams.","Optimized requirements and sprint planning for digital banking workflows."]},{"job_title":"Product Analyst","company":"HDFC Bank","start_date":"Jan 2021","end_date":"Jan 2023","description":["Owned product backlog and collaborated with engineering to deliver releases.","Improved stakeholder communication and reduced requirement ambiguity."]}]}'
    ]

    parser = ResumeSectionLLMParser(client=FakeLLMClient(responses), max_retries=3)
    parsed, status = parser.parse_sections(
        {
            "experience": exp_text,
            "education": "",
            "projects": "",
            "certifications": "",
        }
    )

    assert status["experience"].valid is True
    assert status["experience"].attempts == 2
    assert len(parsed["experience"]) == 2
    assert parsed["experience"][0]["company"] == "OCBC Bank"
    assert parsed["experience"][1]["company"] == "HDFC Bank"


def test_regression_location_split_header_not_merged() -> None:
    text = _read_fixture("problematic_multi_entry_experience_location_split.txt")
    sections = detect_sections(text)
    exp_text = sections.get("experience", "")

    responses = [
        '{"experience":[{"job_title":"Senior Software Engineer","company":"Acme Technologies Pvt Ltd","start_date":"Aug 2022","end_date":"Present","description":["Built backend APIs for workflow automation and reduced manual effort.","Partnered with product team to deliver customer-facing features.","Software Engineer | Beta Systems LLC | Jun 2019 - Jul 2022"]}]}',
        '{"experience":[{"job_title":"Senior Software Engineer","company":"Acme Technologies Pvt Ltd","start_date":"Aug 2022","end_date":"Present","description":["Built backend APIs for workflow automation and reduced manual effort.","Partnered with product team to deliver customer-facing features."]},{"job_title":"Software Engineer","company":"Beta Systems LLC","start_date":"Jun 2019","end_date":"Jul 2022","description":["Developed internal services and improved reliability of data pipelines.","Implemented CI practices and reduced deployment failure rates."]}]}'
    ]

    parser = ResumeSectionLLMParser(client=FakeLLMClient(responses), max_retries=3)
    parsed, status = parser.parse_sections(
        {
            "experience": exp_text,
            "education": "",
            "projects": "",
            "certifications": "",
        }
    )

    assert status["experience"].valid is True
    assert status["experience"].attempts == 2
    assert len(parsed["experience"]) == 2
    assert parsed["experience"][0]["job_title"] == "Senior Software Engineer"
    assert parsed["experience"][1]["job_title"] == "Software Engineer"
