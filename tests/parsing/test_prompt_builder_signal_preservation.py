from __future__ import annotations

from app.llm_engine.prompt_builder import PromptBuilder


def test_compress_generation_input_preserves_signals_except_extreme_raw_text_trim() -> None:
    raw_text = "A" * 15000
    user_input = {
        "raw_resume_text": raw_text,
        "parsed_skills_flat": [f"skill_{i}" for i in range(120)],
        "context_enrichment": {
            "inferred_skills": [f"inferred_{i}" for i in range(80)],
            "evidence": [
                {"signal": f"signal_{i}", "mapped_skill": f"mapped_{i}"}
                for i in range(50)
            ],
            "mode": "raw_text_plus_skill_hints",
        },
        "jd_context": {
            "job_title": "Data Analyst",
            "skills_required": [f"required_{i}" for i in range(60)],
            "skills_optional": [f"optional_{i}" for i in range(60)],
            "responsibilities": [f"responsibility_{i}" for i in range(40)],
            "skills_inferred_from_intent": [f"intent_skill_{i}" for i in range(30)],
            "responsibility_intents": [
                {
                    "cluster": f"cluster_{i}",
                    "intent": f"intent_{i}",
                    "mapped_skills": [f"mapped_skill_{i}_a", f"mapped_skill_{i}_b"],
                    "evidence": [f"evidence_{i}_1", f"evidence_{i}_2"],
                }
                for i in range(15)
            ],
        },
    }

    compressed = PromptBuilder._compress_generation_input(user_input)  # pyright: ignore[reportPrivateUsage]

    assert len(str(compressed.get("raw_resume_text", ""))) == 12000
    assert len(compressed.get("parsed_skills_flat", [])) == 120
    assert len(compressed.get("context_enrichment", {}).get("inferred_skills", [])) == 80
    assert len(compressed.get("jd_context", {}).get("skills_required", [])) == 60
    assert len(compressed.get("jd_context", {}).get("responsibility_intents", [])) == 15


def test_placeholder_prompt_defaults_to_ats_rewrite_mode() -> None:
    prompt = PromptBuilder.build_placeholder_prompt(
        {
            "name": "Candidate",
            "raw_resume_text": "Built dashboards and improved reporting cadence.",
            "experience": [],
            "projects": [],
            "skills": {},
            "education": "B.Tech",
            "certifications": [],
        }
    )

    assert "REWRITE MODE:" in prompt
    assert "ATS_REWRITE mode" in prompt
    assert "Font policy: standard sans serif only (Arial or Calibri), heading size 12, body size 11." in prompt
    assert "Formatting rule: no tables, icons, images, or emojis." in prompt
    assert "Header detail: LinkedIn must remain hyperlink-ready in final rendering." in prompt
    assert "Ensure every bullet starts with a strong past-tense verb unless the role is currently active." in prompt
    assert "Education must list latest degree first and use one concise bullet line for college/institution name only." in prompt


def test_placeholder_prompt_respects_safe_fix_mode() -> None:
    prompt = PromptBuilder.build_placeholder_prompt(
        {
            "name": "Candidate",
            "rewrite_mode": "safe_fix",
            "raw_resume_text": "Built dashboards and improved reporting cadence.",
            "experience": [],
            "projects": [],
            "skills": {},
            "education": "B.Tech",
            "certifications": [],
        }
    )

    assert "REWRITE MODE:" in prompt
    assert "SAFE_FIX mode" in prompt


def test_generation_prompt_keeps_typography_and_layout_rules() -> None:
    prompt = PromptBuilder.build_generation_prompt(
        {
            "name": "Candidate",
            "raw_resume_text": "Built dashboards and improved reporting cadence.",
            "experience": [],
            "projects": [],
            "skills": {},
            "education": "B.Tech",
            "certifications": [],
        }
    )

    assert "Font: Standard sans serif only (Arial or Calibri). Use size 12 for headings and 11 for body text." in prompt
    assert "Layout: Single-column text only. No tables, icons, images, or emojis." in prompt
    assert "Header format requirement: Name line, then LinkedIn (hyperlinked) | Email | Mobile in one horizontal line." in prompt
    assert "Bullet Starter Rule: Every bullet must start with a strong past-tense verb unless the role is current." in prompt
    assert "Education: Latest degree first; use a single concise bullet for the college/institution name only (no long descriptions)." in prompt
