from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from app.parsing.resume_parser import ResumeParser
from app.intelligence.ats_engine import (
    _IMPACT_REASONABLE_SUPPORTING_DIMENSIONS,
    _aggregate_impact_scores,
    _entities_text_blob,
    _impact_score_details,
    _impact_score_from_text,
    _is_candidate_impact_bullet,
    _normalized_bullet_analysis,
    _extract_impact_candidate_bullets,
    compute_ats_score,
)
from app.intelligence.utils import clamp01, flatten_experience_bullets


def _collect_bullets(resume_entities: dict[str, Any]) -> list[str]:
    bullets = flatten_experience_bullets(resume_entities.get("experience", []))
    project_candidates: list[str] = []
    projects = resume_entities.get("projects", [])
    if isinstance(projects, list):
        for item in cast(list[Any], projects):
            if isinstance(item, dict):
                entry = cast(dict[str, Any], item)
                project_text = str(entry.get("text", "")).strip()
                if project_text:
                    project_candidates.append(project_text)
                project_bullets = entry.get("bullets", [])
                if isinstance(project_bullets, list):
                    for bullet in cast(list[Any], project_bullets):
                        text = str(bullet).strip()
                        if text:
                            project_candidates.append(text)
            else:
                text = str(item).strip()
                if text:
                    project_candidates.append(text)

    all_bullets = [*bullets, *project_candidates]
    candidate_bullets = [
        bullet for bullet in all_bullets if _is_candidate_impact_bullet(bullet)
    ]
    if candidate_bullets:
        return candidate_bullets
    if all_bullets:
        return all_bullets
    return _extract_impact_candidate_bullets(resume_entities.get("experience", []))


def _legacy_before_impact_details(
    resume_entities: dict[str, Any],
    resume_text: str,
) -> dict[str, Any]:
    bullets = _collect_bullets(resume_entities)
    if not bullets:
        text_signal = _impact_score_from_text(str(resume_text or ""))
        if text_signal <= 0.0:
            text_signal = _impact_score_from_text(_entities_text_blob(resume_entities))
        return {"score": clamp01(text_signal), "impact_debug": []}

    per_bullet_scores: list[float] = []
    impact_debug: list[dict[str, Any]] = []

    for bullet in bullets:
        text = str(bullet).strip()
        analysis = _normalized_bullet_analysis(text)
        action_score = float(analysis["action_clarity"])
        quant_score = float(analysis["quantified_evidence"])
        result_score = float(analysis["result_outcome"])
        scope_score = float(analysis["scope_scale"])
        complexity_score = float(analysis["complexity_context"])
        ownership_score = float(analysis["ownership_leadership"])
        tool_score = float(analysis["tool_process_method_usage"])

        bullet_score = clamp01(
            (0.25 * action_score)
            + (0.25 * quant_score)
            + (0.20 * result_score)
            + (0.15 * scope_score)
            + (0.10 * complexity_score)
            + (0.05 * ownership_score)
        )

        supporting_dimension_count = sum(
            1
            for field in _IMPACT_REASONABLE_SUPPORTING_DIMENSIONS
            if float(analysis.get(field, 0.0) or 0.0) >= 0.6
        )
        fallback_floor_applied = False
        if (
            (action_score >= 0.8 and result_score >= 0.75)
            or (quant_score >= 0.85 and scope_score >= 0.65)
            or (quant_score >= 0.85 and tool_score >= 0.65)
            or (action_score >= 0.8 and supporting_dimension_count >= 2)
        ) and bullet_score < 0.6:
            bullet_score = 0.6
            fallback_floor_applied = True

        final_bullet_score = clamp01(bullet_score)
        per_bullet_scores.append(final_bullet_score)
        impact_debug.append(
            {
                "bullet": text,
                "action_score": round(action_score, 3),
                "quant_score": round(quant_score, 3),
                "result_score": round(result_score, 3),
                "complexity_score": round(complexity_score, 3),
                "tool_score": round(tool_score, 3),
                "scope_score": round(scope_score, 3),
                "fallback_floor_applied": fallback_floor_applied,
                "final_score": round(final_bullet_score, 3),
            }
        )

    score = _aggregate_impact_scores(per_bullet_scores)
    global_signal = _impact_score_from_text(str(resume_text or ""))
    if global_signal <= 0.0:
        global_signal = _impact_score_from_text(_entities_text_blob(resume_entities))
    score = max(score, 0.70 * global_signal)

    return {
        "score": round(clamp01(score), 3),
        "impact_debug": impact_debug,
    }


def main() -> None:
    resume_path = Path("samples") / "RUCHI VOHRA Resume (1).pdf"
    parser = ResumeParser()
    parsed = parser.parse_file(resume_path, jd_context={}, enable_section_llm=False)
    resume_data = parsed.to_dict()
    resume_entities = cast(dict[str, Any], resume_data.get("entities", {}))
    resume_metadata = cast(dict[str, Any], resume_data.get("metadata", {}))
    resume_sections = cast(dict[str, Any], resume_data.get("sections", {}))
    resume_text = str(resume_data.get("raw_text", "") or "")

    before = _legacy_before_impact_details(resume_entities, resume_text)
    after = _impact_score_details(resume_entities, resume_metadata, resume_text=resume_text)

    # Full ATS run (minimal alignment context) for the same parsed resume.
    full_ats = compute_ats_score(
        skill_alignment={"matched": [], "weak": [], "missing": [], "insights": []},
        experience_alignment={"covered": [], "partial": [], "missing": [], "insights": []},
        resume_entities=resume_entities,
        resume_metadata=resume_metadata,
        jd_context={},
        resume_sections=resume_sections,
        resume_text=resume_text,
    )

    key_checks: dict[str, Any] = {
        "quant_100_plus": [],
        "quant_500_plus": [],
        "quant_25_plus": [],
        "complexity_sql_powerbi_tableau": [],
        "action_analyzed_conducted": [],
    }

    for item in cast(list[dict[str, Any]], after.get("impact_debug", [])):
        bullet = str(item.get("bullet", ""))
        lowered = bullet.lower()
        row = {
            "bullet": bullet,
            "quant_score": item.get("quant_score"),
            "action_score": item.get("action_score"),
            "result_score": item.get("result_score"),
            "complexity_score": item.get("complexity_score"),
            "final_score": item.get("final_score"),
            "fallback_floor_applied": item.get("fallback_floor_applied"),
        }
        if "100+" in bullet:
            key_checks["quant_100_plus"].append(row)
        if "500+" in bullet:
            key_checks["quant_500_plus"].append(row)
        if "25+" in bullet:
            key_checks["quant_25_plus"].append(row)
        if ("sql" in lowered) or ("power bi" in lowered) or ("tableau" in lowered):
            key_checks["complexity_sql_powerbi_tableau"].append(row)
        if ("analyz" in lowered) or ("conducted" in lowered):
            key_checks["action_analyzed_conducted"].append(row)

    output = {
        "resume_path": str(resume_path),
        "before": {
            "final_impact_score": before.get("score"),
            "impact_debug": before.get("impact_debug"),
        },
        "after": {
            "final_impact_score": round(float(after.get("score", 0.0) or 0.0), 3),
            "impact_debug": after.get("impact_debug"),
        },
        "full_ats": {
            "ats_score": full_ats.get("ats_score"),
            "calibrated_ats_score": full_ats.get("calibrated_ats_score"),
            "impact_component": full_ats.get("components", {}).get("impact_score"),
        },
        "key_checks": key_checks,
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
