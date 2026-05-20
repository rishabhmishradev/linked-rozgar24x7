from __future__ import annotations

import base64
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, cast

from fastapi.testclient import TestClient

from app.api_server import app
from app.parsing.resume_parser import ResumeParser


@dataclass
class ResumeAuditIssue:
    code: str
    severity: str
    detail: str


@dataclass
class ResumeAuditResult:
    sample_file: str
    original_ats: int
    fix_before_ats: int
    fix_after_ats: int
    rechecked_ats: int
    improvement_vs_original: int
    optimization_ok: bool
    issue_count: int
    issues: List[Dict[str, Any]]


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _as_dict(value: Any) -> Dict[str, Any]:
    if isinstance(value, dict):
        return cast(Dict[str, Any], value)
    return {}


def _as_list(value: Any) -> List[Any]:
    if isinstance(value, list):
        return cast(List[Any], value)
    return []


def _extract_text_from_api_payload(parsed_payload: Dict[str, Any]) -> str:
    analysis = _as_dict(parsed_payload.get("resume_analysis", {}))
    return str(analysis.get("raw_text", "") or "")


def _collect_optimized_file(fix_payload: Dict[str, Any], fmt: str = "txt") -> bytes:
    files = _as_list(fix_payload.get("files", []))
    for row_any in files:
        row = _as_dict(row_any)
        if not row:
            continue
        if str(row.get("format", "")).lower() != fmt.lower():
            continue
        b64 = str(row.get("base64_data", "") or "")
        if not b64:
            continue
        return base64.b64decode(b64)
    return b""


def _section_quality_issues(original_text: str, optimized_text: str) -> List[ResumeAuditIssue]:
    issues: List[ResumeAuditIssue] = []

    parser = ResumeParser()
    original: Dict[str, Any] = parser.parse_text(original_text).to_dict() if original_text.strip() else {"sections": {}, "entities": {}}
    optimized: Dict[str, Any] = parser.parse_text(optimized_text).to_dict() if optimized_text.strip() else {"sections": {}, "entities": {}}

    orig_sections = _as_dict(original.get("sections", {}))
    opt_sections = _as_dict(optimized.get("sections", {}))

    required_sections = ["experience", "projects", "education", "skills"]
    for sec in required_sections:
        orig_has = bool(str((orig_sections or {}).get(sec, "") or "").strip())
        opt_has = bool(str((opt_sections or {}).get(sec, "") or "").strip())
        if orig_has and not opt_has:
            issues.append(
                ResumeAuditIssue(
                    code=f"section_dropped_{sec}",
                    severity="critical",
                    detail=f"Optimized resume dropped non-empty '{sec}' section from original.",
                )
            )

    # Experience entry regression check
    orig_entities = _as_dict(original.get("entities", {}))
    opt_entities = _as_dict(optimized.get("entities", {}))
    orig_exp = _as_list(orig_entities.get("experience", []))
    opt_exp = _as_list(opt_entities.get("experience", []))
    orig_exp_count = len(orig_exp)
    opt_exp_count = len(opt_exp)

    if orig_exp_count > 0 and opt_exp_count == 0:
        issues.append(
            ResumeAuditIssue(
                code="experience_lost_all",
                severity="critical",
                detail="Optimized resume lost all experience entries.",
            )
        )
    elif orig_exp_count > 1 and opt_exp_count < orig_exp_count:
        issues.append(
            ResumeAuditIssue(
                code="experience_count_regression",
                severity="major",
                detail=f"Optimized experience entries dropped from {orig_exp_count} to {opt_exp_count}.",
            )
        )

    # Basic content anomaly checks
    low = optimized_text.lower()
    if "insufficient_data" in low:
        issues.append(
            ResumeAuditIssue(
                code="placeholder_leak",
                severity="major",
                detail="Optimized resume contains 'insufficient_data' placeholder text.",
            )
        )

    for marker in ("[x]%", "xx%", "<metric>", "lorem ipsum"):
        if marker in low:
            issues.append(
                ResumeAuditIssue(
                    code="placeholder_metric",
                    severity="major",
                    detail=f"Optimized resume contains placeholder token: {marker}",
                )
            )

    return issues


def run_audit(sample_limit: int | None = None) -> Dict[str, Any]:
    samples_dir = Path("samples")
    sample_files = sorted(
        [
            p for p in samples_dir.glob("*.pdf")
            if "optimized_resume" not in p.name.lower()
        ]
    )
    if sample_limit is not None:
        sample_files = sample_files[:sample_limit]

    client = TestClient(app)
    results: List[ResumeAuditResult] = []

    for sample in sample_files:
        original_bytes = sample.read_bytes()

        analyze_resp = client.post(
            "/api/ats/analyze",
            files={"resume_file": (sample.name, original_bytes, "application/pdf")},
        )
        if analyze_resp.status_code != 200:
            issue = ResumeAuditIssue(
                code="analyze_failed",
                severity="critical",
                detail=f"ATS analyze failed with status {analyze_resp.status_code}",
            )
            results.append(
                ResumeAuditResult(
                    sample_file=sample.name,
                    original_ats=0,
                    fix_before_ats=0,
                    fix_after_ats=0,
                    rechecked_ats=0,
                    improvement_vs_original=0,
                    optimization_ok=False,
                    issue_count=1,
                    issues=[asdict(issue)],
                )
            )
            continue

        analyze_payload = analyze_resp.json()
        original_ats = _safe_int(analyze_payload.get("ats_score", 0))

        fix_resp = client.post(
            "/api/v1/analyze/ats/fix",
            files={"resume_file": (sample.name, original_bytes, "application/pdf")},
        )
        if fix_resp.status_code != 200:
            issue = ResumeAuditIssue(
                code="fix_failed",
                severity="critical",
                detail=f"ATS fix failed with status {fix_resp.status_code}: {fix_resp.text[:300]}",
            )
            results.append(
                ResumeAuditResult(
                    sample_file=sample.name,
                    original_ats=original_ats,
                    fix_before_ats=0,
                    fix_after_ats=0,
                    rechecked_ats=0,
                    improvement_vs_original=0,
                    optimization_ok=False,
                    issue_count=1,
                    issues=[asdict(issue)],
                )
            )
            continue

        fix_payload = fix_resp.json()
        fix_before = _safe_int(fix_payload.get("before_score", 0))
        fix_after = _safe_int(fix_payload.get("after_score", 0))

        optimized_txt = _collect_optimized_file(fix_payload, "txt").decode("utf-8", errors="replace")

        # Re-check ATS with optimized text as a plain text resume upload.
        recheck_resp = client.post(
            "/api/ats/analyze",
            files={"resume_file": (f"{sample.stem}_optimized.txt", optimized_txt.encode("utf-8"), "text/plain")},
        )
        rechecked_ats = _safe_int(recheck_resp.json().get("ats_score", 0)) if recheck_resp.status_code == 200 else 0

        original_text = _extract_text_from_api_payload(analyze_payload)
        issues = _section_quality_issues(original_text=original_text, optimized_text=optimized_txt)

        if fix_after < original_ats:
            issues.append(
                ResumeAuditIssue(
                    code="score_regression",
                    severity="critical",
                    detail=f"Fix API after_score regressed from {original_ats} to {fix_after}.",
                )
            )
        if rechecked_ats < original_ats:
            issues.append(
                ResumeAuditIssue(
                    code="recheck_score_regression",
                    severity="major",
                    detail=f"Rechecked ATS score regressed from {original_ats} to {rechecked_ats}.",
                )
            )

        results.append(
            ResumeAuditResult(
                sample_file=sample.name,
                original_ats=original_ats,
                fix_before_ats=fix_before,
                fix_after_ats=fix_after,
                rechecked_ats=rechecked_ats,
                improvement_vs_original=fix_after - original_ats,
                optimization_ok=len(issues) == 0,
                issue_count=len(issues),
                issues=[asdict(x) for x in issues],
            )
        )

    critical = 0
    major = 0
    for row in results:
        for issue in row.issues:
            sev = str(issue.get("severity", "")).lower()
            if sev == "critical":
                critical += 1
            elif sev == "major":
                major += 1

    return {
        "total_samples": len(results),
        "passed": sum(1 for r in results if r.optimization_ok),
        "failed": sum(1 for r in results if not r.optimization_ok),
        "critical_issues": critical,
        "major_issues": major,
        "results": [asdict(r) for r in results],
    }


if __name__ == "__main__":
    report = run_audit(sample_limit=None)
    out = Path("e2e_audit_report.json")
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({
        "total_samples": report["total_samples"],
        "passed": report["passed"],
        "failed": report["failed"],
        "critical_issues": report["critical_issues"],
        "major_issues": report["major_issues"],
        "report_file": str(out),
    }, indent=2))
