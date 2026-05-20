from __future__ import annotations

from app.api_server import (  # pyright: ignore[reportPrivateUsage]
    _build_scoring_jd_context,
    _collect_jd_text_inputs,
)


def test_collect_jd_text_inputs_preserves_original_content_and_order() -> None:
    jd_primary = "  We need Python and AWS.\nMust build APIs.  "
    jd_secondary = "Need Terraform and Kubernetes."

    inputs = _collect_jd_text_inputs(jd_primary, [jd_secondary, "", "   "])

    assert len(inputs) == 2
    assert inputs[0] == jd_primary
    assert inputs[1] == jd_secondary


def test_build_scoring_jd_context_merges_multiple_jds() -> None:
    jd_one = """
    Required Skills:
    - Python
    - FastAPI
    Responsibilities:
    - Build REST APIs
    - Design backend services
    """

    jd_two = """
    Required Skills:
    - AWS
    - Docker
    Responsibilities:
    - Deploy cloud infrastructure
    - Maintain CI/CD pipelines
    """

    merged = _build_scoring_jd_context("", [jd_one, jd_two])

    assert merged is not None
    assert merged.get("source_jd_count") == 2
    assert merged.get("source_jd_texts") == [jd_one, jd_two]

    required = {str(item).lower() for item in merged.get("skills_required", [])}
    responsibilities = [str(item).lower() for item in merged.get("responsibilities", [])]

    assert "python" in required
    assert "aws" in required
    assert any("build" in item and "api" in item for item in responsibilities)
    assert any("deploy" in item or "cloud" in item for item in responsibilities)
