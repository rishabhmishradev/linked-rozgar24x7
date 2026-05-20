"""FastAPI API layer for frontend integration.

This module exposes versioned HTTP endpoints while delegating to existing
parsing, intelligence, and LLM services without changing core business logic.
"""

from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import hmac
import json
import logging
import os
import re
import tempfile
import time
from pathlib import Path
from typing import Any, Literal, cast
from zoneinfo import ZoneInfo

import firebase_admin
from firebase_admin import auth, credentials

from fastapi import Cookie, Depends, FastAPI, File, Form, HTTPException, Query, Request, Response, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.analytics import EngagementEvent, EngagementTracker
from app.integrations.apify_linkedin import fetch_linkedin_profile
from app.intelligence.ats_engine import (
    ROLE_PROFILES,
    compute_ats_score,
    compute_resume_only_score,
    format_role_profile_label,
    list_role_profile_options,
    normalized_visible_component_score_result,
)
from app.intelligence.context_enrichment import enrich_jd_context, enrich_resume_context, prepare_jd_for_scoring
from app.intelligence.experience_alignment import align_experience
from app.intelligence.resume_analysis_service import ResumeAnalysisService
from app.intelligence.skill_alignment import align_skills
from app.intelligence.utils import flatten_experience_bullets
from app.llm_engine.llm_analysis_engine import LLMAnalysisEngine
from app.parsing.jd_parser import parse_job_description
from app.parsing.resume_parser import ParsingError, ResumeParser, SectionError
from app.parsing.text_extractor import ExtractionError, UnsupportedFileTypeError
from app.storage.ats_submission_store import AtsSubmissionStore
from app.storage.candidate_dashboard_store import CandidateDashboardStore
from app.storage.enhancement_submission_store import EnhancementSubmissionStore
from app.storage.iiitb_candidate_details_store import IiitbCandidateDetailsStore
from app.storage.krutanic_candidate_details_store import KrutanicCandidateDetailsStore


Severity = Literal["Critical", "Major", "Minor"]
AnalyzeMode = Literal["jd", "resume_only"]
RewriteMode = Literal["ats_rewrite", "safe_fix"]

API_VERSION = "v1"
SUPPORTED_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt", ".rtf", ".md"}
SUPPORTED_IIITB_DOCUMENT_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".doc", ".docx"}
DEFAULT_ATS_MAX_UPLOAD_MB = 10
PARSER_SECTION_LLM_ENABLED = False
REPO_JD_DIR = Path(__file__).resolve().parent / "JD"
DASHBOARD_AUTH_COOKIE_NAME = "rozgar_sales_dashboard_session"
DASHBOARD_AUTH_TTL_SECONDS = 60 * 60 * 12
DISPLAY_TIMEZONE = ZoneInfo("Asia/Kolkata")
IIITB_COMPANY_SLUG = "iiitb"
KRUTANIC_COMPANY_SLUG = "krutanic"

logger = logging.getLogger(__name__)
engagement_tracker = EngagementTracker.from_env()


class HealthResponse(BaseModel):
    status: str
    version: str


class ParseJDRequest(BaseModel):
    jd_text: str = Field(default="", description="Raw job description text")
    jd_texts: list[str] = Field(default_factory=list, description="Optional additional raw JD texts")
    use_repo_jd_library: bool = Field(default=False, description="Include all .txt JD files from app/JD")


class ParseJDResponse(BaseModel):
    ok: bool
    jd_analysis: dict[str, Any]


class RoleProfileJDResponse(BaseModel):
    ok: bool
    role: str
    jd_text: str


class RoleProfileOption(BaseModel):
    value: str
    label: str


class RoleProfileListResponse(BaseModel):
    ok: bool
    roles: list[RoleProfileOption]


class ParseResumeResponse(BaseModel):
    ok: bool
    filename: str
    resume_analysis: dict[str, Any]


class ImproveSubmitResponse(BaseModel):
    ok: bool
    candidate_id: str | None = None
    bucket_name: str | None = None
    object_key: str | None = None
    resume_link: str | None = None
    candidate_submitted_date: str | None = None
    linkedin_profile_status: str = ""
    linkedin_profile_error: str = ""


class LinkedinProfileFetchRequest(BaseModel):
    linkedin_profile_url: str = Field(..., min_length=1, description="Public LinkedIn profile URL")


class LinkedinProfileFetchResponse(BaseModel):
    ok: bool
    requested_url: str
    normalized_url: str
    profile_data: dict[str, Any] = Field(default_factory=dict)


class CandidateSubmissionItem(BaseModel):
    candidate_id: str
    candidate_name: str
    candidate_email_address: str
    phone_number: str
    candidate_submitted_date: str
    resume_link: str
    bucket_name: str
    s3_key: str
    company_slug: str = ""
    candidate_uid: str = ""
    job_role: str = ""
    linkedin_profile_link: str = ""
    ats_score: int | None = None
    aadhar_card_no: str = ""
    pan_card_no: str = ""
    passport_no: str = ""
    status: str = "submitted"
    resume_file_size_bytes: int = 0
    aadhar_card_doc_link: str = ""
    pan_card_doc_link: str = ""
    tenth_marksheet_doc_link: str = ""
    twelfth_marksheet_doc_link: str = ""
    university_marksheet_doc_link: str = ""
    linkedin_profile_status: str = ""
    linkedin_profile_fetched_at: str = ""
    linkedin_profile_error: str = ""
    linkedin_profile_data: dict[str, Any] = Field(default_factory=dict)


class CandidateSubmissionsResponse(BaseModel):
    candidates: list[CandidateSubmissionItem]


class BreakdownItem(BaseModel):
    id: str
    name: str
    score: int
    total: int
    desc: str


class IssueItem(BaseModel):
    severity: Severity
    text: str


class AtsAnalyzeResponse(BaseModel):
    ok: bool
    mode: AnalyzeMode
    target_role: str
    decision: str
    confidence: float
    score: int
    percentile: float | None = None
    reasons: list[str]
    fail_reasons: list[str]
    ats_score: int
    components: dict[str, Any]
    breakdown: list[BreakdownItem]
    issues: list[IssueItem]
    raw: dict[str, Any]
    resume_parse: dict[str, Any] = Field(default_factory=dict)


class AtsStoredSubmissionItem(BaseModel):
    submission_id: str
    analysis_mode: str
    bucket_name: str
    created_at: str
    job_description: str
    job_role: str
    resume_link: str
    source: str
    s3_key: str = ""


class AtsStoredSubmissionsResponse(BaseModel):
    submissions: list[AtsStoredSubmissionItem]


class FullAnalysisResponse(BaseModel):
    ok: bool
    result: dict[str, Any]


class GeneratedFileItem(BaseModel):
    format: Literal["txt", "pdf", "docx"]
    filename: str
    mime_type: str
    base64_data: str


class AtsFixResponse(BaseModel):
    ok: bool
    mode: AnalyzeMode
    rewrite_mode: RewriteMode
    target_role: str
    before_decision: str
    after_decision: str
    before_confidence: float
    after_confidence: float
    before_score: int
    after_score: int
    before_text: str
    optimized_text: str
    latex_source: str
    files: list[GeneratedFileItem]
    notes: list[str]
    resume_parse: dict[str, Any] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    detail: str


class EngagementEventRequest(BaseModel):
    event_name: str = Field(..., min_length=1, max_length=64)
    page_path: str = Field(default="/", max_length=256)
    route_group: str = Field(default="/", max_length=128)
    occurred_at: str | None = Field(default=None, max_length=64)
    session_id: str = Field(..., min_length=1, max_length=128)
    company_slug: str | None = Field(default=None, max_length=80)
    referrer: str | None = Field(default=None, max_length=256)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EngagementEventResponse(BaseModel):
    ok: bool
    received_at: str


class DashboardAuthRequest(BaseModel):
    email: str = Field(..., min_length=1, max_length=320)
    password: str = Field(..., min_length=1, max_length=128)


class DashboardAuthResponse(BaseModel):
    ok: bool
    authenticated: bool
    email: str | None = None


class CandidateDashboardStats(BaseModel):
    total_ats_records: int
    ats_submitted_today: int
    total_enhancement_records: int
    enhancement_resumes_submitted: int


class CandidateDashboardRow(BaseModel):
    candidate_key: str
    uid: str = ""
    resume_id: str = ""
    name: str = ""
    email: str = ""
    phone: str = ""
    job_role: str = ""
    job_description: str = ""
    status: str = "ATS Checking"
    ats_analysis_count: int = 0
    last_score: int | None = None
    old_resume_name: str = ""
    old_resume_download_id: str = ""
    old_resume_source: str = ""
    old_resume_candidate_id: str = ""
    old_resume_submitted_at: str = ""
    old_resume_submitted_date_display: str = ""
    maximum_score: str = ""
    enhanced_resume_name: str = ""
    enhanced_resume_uploaded_at: str = ""
    enhanced_resume_uploaded_date_display: str = ""
    mail_status: str = "not sent"
    whatsapp_status: str = "not sent"
    call_by: str = ""
    payment_status: str = "not received"
    plan: str = ""
    amount_paid: str = ""
    resume_sent: bool = False
    call_status: str = ""
    remark: str = ""


class CandidateDashboardResponse(BaseModel):
    stats: CandidateDashboardStats
    rows: list[CandidateDashboardRow]


class CandidateDashboardUpdateRequest(BaseModel):
    resume_id: str = ""
    uid: str = ""
    name: str = ""
    email: str = ""
    phone: str = ""
    job_role: str = ""
    job_description: str = ""
    maximum_score: str = ""
    enhanced_resume_uploaded_at: str = ""
    mail_status: str = "not sent"
    whatsapp_status: str = "not sent"
    call_by: str = ""
    payment_status: str = "not received"
    plan: str = ""
    amount_paid: str = ""
    resume_sent: bool = False
    call_status: str = ""
    remark: str = ""


app = FastAPI(
    title="Resume Builder API",
    version="1.0.0",
    description="Versioned API wrappers for resume parsing and ATS analysis.",
)


def _frontend_origins() -> list[str]:
    raw = os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    )
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def _dashboard_auth_email() -> str:
    return os.getenv("SALES_DASHBOARD_EMAIL", "salesteam@rozgar24x7.com").strip().lower()


def _dashboard_auth_password() -> str:
    return os.getenv("SALES_DASHBOARD_PASSWORD", "salespass123")


def _krutanic_dashboard_email() -> str:
    return os.getenv("KRUTANIC_DASHBOARD_EMAIL", "shanthi_hr@krutanic.com").strip().lower()


def _krutanic_dashboard_password() -> str:
    return os.getenv("KRUTANIC_DASHBOARD_PASSWORD", "Krutanic@123")


def _dashboard_auth_matches(email: str, password: str) -> bool:
    if email == _dashboard_auth_email() and password == _dashboard_auth_password():
        return True
    if email == _krutanic_dashboard_email() and password == _krutanic_dashboard_password():
        return True
    return False


def _dashboard_auth_secret() -> str:
    return (
        os.getenv("SALES_DASHBOARD_SECRET")
        or os.getenv("JWT_SECRET")
        or "rozgar-sales-dashboard-secret"
    )


def _dashboard_cookie_secure() -> bool:
    explicit = os.getenv("SALES_DASHBOARD_COOKIE_SECURE", "").strip().lower()
    if explicit in {"1", "true", "yes", "on"}:
        return True
    if explicit in {"0", "false", "no", "off"}:
        return False
    environment = os.getenv("APP_ENVIRONMENT", "").strip().lower()
    return environment in {"test", "org-prod", "prod", "production"}


def _dashboard_local_bypass_enabled(request: Request) -> bool:
    explicit = os.getenv("DASHBOARD_LOCAL_BYPASS", "").strip().lower()
    if explicit in {"0", "false", "no", "off"}:
        return False

    host = request.headers.get("host", "").strip().lower()
    if "localhost" not in host and "127.0.0.1" not in host:
        return False

    if explicit in {"1", "true", "yes", "on"}:
        return True

    environment = os.getenv("APP_ENVIRONMENT", "").strip().lower()
    return environment in {"", "local", "dev", "development"}


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("utf-8").rstrip("=")


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(f"{value}{padding}")


def _create_dashboard_session_token(email: str) -> str:
    payload = json.dumps(
        {
            "email": email.strip().lower(),
            "exp": int(time.time()) + DASHBOARD_AUTH_TTL_SECONDS,
        },
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    signature = hmac.new(
        _dashboard_auth_secret().encode("utf-8"),
        payload,
        hashlib.sha256,
    ).digest()
    return f"{_b64url_encode(payload)}.{_b64url_encode(signature)}"


def _verify_dashboard_session_token(token: str | None) -> str | None:
    cleaned = str(token or "").strip()
    if not cleaned or "." not in cleaned:
        return None

    encoded_payload, encoded_signature = cleaned.split(".", 1)
    try:
        payload = _b64url_decode(encoded_payload)
        signature = _b64url_decode(encoded_signature)
    except Exception:
        return None

    expected_signature = hmac.new(
        _dashboard_auth_secret().encode("utf-8"),
        payload,
        hashlib.sha256,
    ).digest()
    if not hmac.compare_digest(signature, expected_signature):
        return None

    try:
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None

    email = str(data.get("email") or "").strip().lower()
    expires_at = int(data.get("exp") or 0)
    if not email or expires_at <= int(time.time()):
        return None
    return email


def _dashboard_auth_state(session_token: str | None) -> DashboardAuthResponse:
    email = _verify_dashboard_session_token(session_token)
    return DashboardAuthResponse(ok=True, authenticated=bool(email), email=email)


def _require_dashboard_auth(
    request: Request,
    session_token: str | None = Cookie(default=None, alias=DASHBOARD_AUTH_COOKIE_NAME),
) -> str:
    if _dashboard_local_bypass_enabled(request):
        return "local-dashboard-bypass"

    email = _verify_dashboard_session_token(session_token)
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Dashboard authentication required")
    return email


app.add_middleware(
    CORSMiddleware,
    allow_origins=_frontend_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(UnsupportedFileTypeError)
async def unsupported_file_handler(_request: Any, exc: UnsupportedFileTypeError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(ExtractionError)
async def extraction_handler(_request: Any, exc: ExtractionError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(SectionError)
async def section_handler(_request: Any, exc: SectionError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(ParsingError)
async def parsing_handler(_request: Any, exc: ParsingError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


def _validate_extension(upload: UploadFile) -> str:
    suffix = Path(upload.filename or "").suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise HTTPException(status_code=400, detail=f"Unsupported file type '{suffix}'. Allowed: {allowed}")
    return suffix


def _validate_iiitb_document_extension(upload: UploadFile) -> str:
    suffix = Path(upload.filename or "").suffix.lower()
    if suffix not in SUPPORTED_IIITB_DOCUMENT_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_IIITB_DOCUMENT_EXTENSIONS))
        raise HTTPException(status_code=400, detail=f"Unsupported IIITB document type '{suffix}'. Allowed: {allowed}")
    return suffix


async def _write_upload_to_temp(upload: UploadFile, suffix: str) -> Path:
    data = await upload.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
        temp.write(data)
        return Path(temp.name)


def _percent(value: Any) -> int:
    try:
        return int(round(float(value) * 100))
    except (TypeError, ValueError):
        return 0


def _coerce_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return cast(list[Any], value)
    return []


def _coerce_dict(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return cast(dict[str, Any], value)
    return {}


def _normalize_rewrite_mode(raw: str) -> RewriteMode:
    value = str(raw or "").strip().lower()
    if value in {"safe_fix", "safe", "edit", "edit_mode"}:
        return "safe_fix"
    return "ats_rewrite"


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _parse_iso_timestamp(raw: str | None) -> datetime:
    cleaned = str(raw or "").strip()
    if not cleaned:
        return datetime.now(timezone.utc)

    try:
        parsed = datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
    except ValueError:
        return datetime.now(timezone.utc)

    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _normalize_email(value: str | None) -> str:
    return str(value or "").strip().lower()


def _normalize_phone(value: str | None) -> str:
    digits = re.sub(r"\D+", "", str(value or ""))
    return digits[-10:] if len(digits) >= 10 else digits


def _candidate_key_from_values(*, uid: str = "", email: str = "", phone: str = "", fallback: str = "") -> str:
    cleaned_uid = str(uid or "").strip()
    if cleaned_uid:
        return cleaned_uid

    cleaned_email = _normalize_email(email)
    if cleaned_email:
        return cleaned_email

    cleaned_phone = _normalize_phone(phone)
    if cleaned_phone:
        return cleaned_phone

    return str(fallback or "").strip()


def _normalize_group_text(value: str | None) -> str:
    cleaned = re.sub(r"\s+", " ", str(value or "").strip()).strip()
    return cleaned.lower()


def _dashboard_group_date_key(raw: str | None) -> str:
    cleaned = str(raw or "").strip()
    if not cleaned:
        return ""
    return _parse_iso_timestamp(cleaned).astimezone(DISPLAY_TIMEZONE).strftime("%Y-%m-%d")


def _dashboard_group_identity_key(
    *,
    uid: str = "",
    login_email: str = "",
    email: str = "",
    phone: str = "",
    fallback: str = "",
) -> str:
    cleaned_login_email = _normalize_email(login_email)
    if cleaned_login_email:
        return f"email:{cleaned_login_email}"

    cleaned_email = _normalize_email(email)
    if cleaned_email:
        return f"email:{cleaned_email}"

    cleaned_uid = str(uid or "").strip()
    if cleaned_uid:
        return f"uid:{cleaned_uid}"

    cleaned_phone = _normalize_phone(phone)
    if cleaned_phone:
        return f"phone:{cleaned_phone}"

    cleaned_fallback = str(fallback or "").strip()
    if cleaned_fallback:
        return f"fallback:{cleaned_fallback}"

    return ""


def _dashboard_group_components(
    *,
    job_role: str = "",
    uid: str = "",
    login_email: str = "",
    email: str = "",
    phone: str = "",
    submitted_at: str = "",
    fallback: str = "",
) -> tuple[str, str, str]:
    role_key = _normalize_group_text(job_role) or "_no_role_"
    identity_key = _dashboard_group_identity_key(
        uid=uid,
        login_email=login_email,
        email=email,
        phone=phone,
        fallback=fallback,
    ) or "_no_identity_"
    date_key = _dashboard_group_date_key(submitted_at) or "_undated_"
    return role_key, identity_key, date_key


def _dashboard_group_key(
    *,
    job_role: str = "",
    uid: str = "",
    login_email: str = "",
    email: str = "",
    phone: str = "",
    submitted_at: str = "",
    fallback: str = "",
) -> tuple[str, str, str, str]:
    role_key, identity_key, date_key = _dashboard_group_components(
        job_role=job_role,
        uid=uid,
        login_email=login_email,
        email=email,
        phone=phone,
        submitted_at=submitted_at,
        fallback=fallback,
    )
    fingerprint = json.dumps(
        {
            "role": role_key,
            "identity": identity_key,
            "date": date_key,
        },
        ensure_ascii=True,
        sort_keys=True,
    )
    digest = hashlib.sha1(fingerprint.encode("utf-8")).hexdigest()[:24]
    return f"dashboard-{digest}", role_key, identity_key, date_key


def _parse_resume_contact_fields(resume_entities: dict[str, Any]) -> tuple[str, str, str]:
    contact = _coerce_dict(resume_entities.get("contact"))
    parsed_name = str(
        contact.get("name")
        or resume_entities.get("name")
        or ""
    ).strip()
    parsed_email = str(contact.get("email") or "").strip().lower()
    parsed_phone = str(contact.get("phone") or "").strip()
    return parsed_name, parsed_email, parsed_phone


def _format_dashboard_date(raw: str | None) -> str:
    cleaned = str(raw or "").strip()
    if not cleaned:
        return ""
    return _parse_iso_timestamp(cleaned).astimezone(DISPLAY_TIMEZONE).strftime("%d %b %Y")


def _safe_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _latest_item_by_datetime(items: list[dict[str, Any]], field_name: str) -> dict[str, Any] | None:
    if not items:
        return None
    return max(items, key=lambda item: _parse_iso_timestamp(str(item.get(field_name) or "")))


def _init_firebase_admin() -> None:
    if not firebase_admin._apps:
        key_path = Path(__file__).resolve().parent.parent / "frontend" / "serviceAccountKey.json"
        if key_path.exists():
            cred = credentials.Certificate(str(key_path))
            firebase_admin.initialize_app(cred)
        else:
            firebase_admin.initialize_app()


def _get_all_firebase_users() -> list[dict[str, Any]]:
    _init_firebase_admin()
    users = []
    try:
        page = auth.list_users()
        while page:
            for user in page.users:
                users.append({
                    "uid": user.uid,
                    "email": user.email or "",
                    "name": user.display_name or "",
                    "phone": user.phone_number or ""
                })
            page = page.get_next_page()
    except Exception as e:
        logger.error(f"Error fetching Firebase users: {e}")
    return users


def _build_candidate_dashboard_payload(limit: int = 500) -> CandidateDashboardResponse:
    ats_store = AtsSubmissionStore.from_env()
    enhancement_store = EnhancementSubmissionStore.from_env()
    dashboard_store = CandidateDashboardStore.from_env()

    ats_rows = []
    if ats_store.is_configured():
        try:
            ats_rows = ats_store.list_submissions(limit=limit)
        except Exception as e:
            logger.error(f"Failed to fetch ATS submissions: {e}")

    enhancement_rows = []
    if enhancement_store.is_configured():
        try:
            enhancement_rows = enhancement_store.list_submissions(limit=limit)
        except Exception as e:
            logger.error(f"Failed to fetch enhancement submissions: {e}")

    dashboard_rows = []
    dashboard_rows_all = []
    if dashboard_store.is_configured():
        try:
            dashboard_rows_all = dashboard_store.list_details(limit=limit, include_deleted=True)
            dashboard_rows = [
                row for row in dashboard_rows_all
                if str(row.get("status") or "not deleted").strip().lower() != "deleted"
            ]
        except Exception as e:
            logger.error(f"Failed to fetch dashboard details: {e}")
    
    firebase_users = _get_all_firebase_users()

    ats_today = datetime.now(timezone.utc).date()

    ats_total = len(ats_rows)
    ats_submitted_today = sum(
        1 for row in ats_rows
        if _parse_iso_timestamp(str(row.get("created_at") or "")).date() == ats_today
    )
    total_enhancement_records = len(enhancement_rows)
    enhancement_resumes_submitted = sum(
        1 for row in dashboard_rows
        if str(row.get("enhanced_resume_object_key") or "").strip()
    )

    ats_by_key: dict[str, list[dict[str, Any]]] = {}
    ats_submission_to_group_key: dict[str, str] = {}
    group_meta_by_key: dict[str, dict[str, Any]] = {}
    group_keys_by_identity_role_date: dict[tuple[str, str, str], list[str]] = {}
    group_keys_by_identity_role: dict[tuple[str, str], list[str]] = {}
    group_keys_by_identity: dict[str, list[str]] = {}

    for row in ats_rows:
        candidate_key, role_key, identity_key, date_key = _dashboard_group_key(
            job_role=str(row.get("job_role") or ""),
            uid=str(row.get("firebase_user_uid") or ""),
            login_email=str(row.get("firebase_user_email") or ""),
            email=str(row.get("parsed_candidate_email") or ""),
            phone=str(row.get("parsed_phone_number") or ""),
            submitted_at=str(row.get("created_at") or ""),
            fallback=str(row.get("submission_id") or ""),
        )
        row["candidate_key"] = candidate_key
        row["_group_role_key"] = role_key
        row["_group_identity_key"] = identity_key
        row["_group_date_key"] = date_key
        ats_by_key.setdefault(candidate_key, []).append(row)

        submission_id = str(row.get("submission_id") or "").strip()
        if submission_id:
            ats_submission_to_group_key[submission_id] = candidate_key

    for candidate_key, grouped_rows in ats_by_key.items():
        latest_ats = _latest_item_by_datetime(grouped_rows, "created_at") or grouped_rows[0]
        identity_key = str(latest_ats.get("_group_identity_key") or "").strip()
        role_key = str(latest_ats.get("_group_role_key") or "").strip()
        date_key = str(latest_ats.get("_group_date_key") or "").strip()
        group_meta_by_key[candidate_key] = {
            "identity_key": identity_key,
            "role_key": role_key,
            "date_key": date_key,
            "latest_ats_created_at": str(latest_ats.get("created_at") or "").strip(),
        }
        if identity_key:
            group_keys_by_identity.setdefault(identity_key, []).append(candidate_key)
            if role_key:
                group_keys_by_identity_role.setdefault((identity_key, role_key), []).append(candidate_key)
            if role_key and date_key:
                group_keys_by_identity_role_date.setdefault((identity_key, role_key, date_key), []).append(candidate_key)

    def _sort_group_keys(candidate_keys: list[str]) -> list[str]:
        return sorted(
            candidate_keys,
            key=lambda key: str(group_meta_by_key.get(key, {}).get("latest_ats_created_at") or ""),
            reverse=True,
        )

    for identity_key, candidate_keys in list(group_keys_by_identity.items()):
        group_keys_by_identity[identity_key] = _sort_group_keys(candidate_keys)
    for index_key, candidate_keys in list(group_keys_by_identity_role.items()):
        group_keys_by_identity_role[index_key] = _sort_group_keys(candidate_keys)
    for index_key, candidate_keys in list(group_keys_by_identity_role_date.items()):
        group_keys_by_identity_role_date[index_key] = _sort_group_keys(candidate_keys)

    def _match_existing_group_key(
        *,
        existing_candidate_key: str = "",
        resume_id: str = "",
        job_role: str = "",
        uid: str = "",
        login_email: str = "",
        email: str = "",
        phone: str = "",
        submitted_at: str = "",
    ) -> str:
        cleaned_existing_candidate_key = str(existing_candidate_key or "").strip()
        if cleaned_existing_candidate_key in group_meta_by_key:
            return cleaned_existing_candidate_key

        cleaned_resume_id = str(resume_id or "").strip()
        if cleaned_resume_id and cleaned_resume_id in ats_submission_to_group_key:
            return ats_submission_to_group_key[cleaned_resume_id]

        role_key, identity_key, date_key = _dashboard_group_components(
            job_role=job_role,
            uid=uid,
            login_email=login_email,
            email=email,
            phone=phone,
            submitted_at=submitted_at,
            fallback=cleaned_existing_candidate_key,
        )
        if identity_key != "_no_identity_" and role_key != "_no_role_" and date_key != "_undated_":
            exact_match = group_keys_by_identity_role_date.get((identity_key, role_key, date_key), [])
            if exact_match:
                return exact_match[0]
        if identity_key != "_no_identity_" and role_key != "_no_role_":
            role_match = group_keys_by_identity_role.get((identity_key, role_key), [])
            if role_match:
                return role_match[0]
        if identity_key != "_no_identity_":
            identity_match = group_keys_by_identity.get(identity_key, [])
            if identity_match:
                return identity_match[0]
        return cleaned_existing_candidate_key

    enhancement_by_key: dict[str, list[dict[str, Any]]] = {}
    row_identity_by_key: dict[str, str] = {}
    for candidate_key, meta in group_meta_by_key.items():
        identity_key = str(meta.get("identity_key") or "").strip()
        if identity_key:
            row_identity_by_key[candidate_key] = identity_key

    for row in enhancement_rows:
        identity_fallback_key = _candidate_key_from_values(
            uid=str(row.get("candidate_uid") or ""),
            email=str(row.get("candidate_email_address") or ""),
            phone=str(row.get("phone_number") or ""),
            fallback=str(row.get("candidate_id") or ""),
        )
        candidate_key = _match_existing_group_key(
            existing_candidate_key=identity_fallback_key,
            uid=str(row.get("candidate_uid") or ""),
            email=str(row.get("candidate_email_address") or ""),
            phone=str(row.get("phone_number") or ""),
            submitted_at=str(row.get("candidate_submitted_date") or ""),
        )
        if not candidate_key:
            continue
        row["candidate_key"] = candidate_key
        enhancement_by_key.setdefault(candidate_key, []).append(row)

        identity_key = _dashboard_group_identity_key(
            uid=str(row.get("candidate_uid") or ""),
            email=str(row.get("candidate_email_address") or ""),
            phone=str(row.get("phone_number") or ""),
            fallback=identity_fallback_key,
        )
        if identity_key and candidate_key not in row_identity_by_key:
            row_identity_by_key[candidate_key] = identity_key

    dashboard_by_key: dict[str, dict[str, Any]] = {}
    deleted_candidate_keys: set[str] = set()
    for row in dashboard_rows_all:
        existing_candidate_key = str(row.get("candidate_key") or "").strip()
        candidate_key = _match_existing_group_key(
            existing_candidate_key=existing_candidate_key,
            resume_id=str(row.get("resume_id") or ""),
            job_role=str(row.get("job_role") or ""),
            uid=str(row.get("uid") or ""),
            email=str(row.get("email") or ""),
            phone=str(row.get("phone") or ""),
            submitted_at=str(row.get("created_at") or row.get("updated_at") or ""),
        )
        if not candidate_key:
            continue

        if str(row.get("status") or "not deleted").strip().lower() == "deleted":
            deleted_candidate_keys.add(candidate_key)
            continue

        previous = dashboard_by_key.get(candidate_key)
        if previous is None or _parse_iso_timestamp(str(row.get("updated_at") or row.get("created_at") or "")) >= _parse_iso_timestamp(
            str(previous.get("updated_at") or previous.get("created_at") or "")
        ):
            dashboard_by_key[candidate_key] = row

        identity_key = _dashboard_group_identity_key(
            uid=str(row.get("uid") or ""),
            email=str(row.get("email") or ""),
            phone=str(row.get("phone") or ""),
            fallback=existing_candidate_key,
        )
        if identity_key and candidate_key not in row_identity_by_key:
            row_identity_by_key[candidate_key] = identity_key

    firebase_by_identity: dict[str, dict[str, Any]] = {}
    for fb_user in firebase_users:
        identity_key = _dashboard_group_identity_key(
            uid=str(fb_user.get("uid") or ""),
            login_email=str(fb_user.get("email") or ""),
            email=str(fb_user.get("email") or ""),
            phone=str(fb_user.get("phone") or ""),
        )
        if not identity_key:
            continue
        firebase_by_identity[identity_key] = fb_user

    firebase_only_keys: list[str] = []
    represented_identities = set(row_identity_by_key.values())
    for identity_key, fb_user in firebase_by_identity.items():
        if identity_key in represented_identities:
            continue
        candidate_key = _candidate_key_from_values(
            uid=str(fb_user.get("uid") or ""),
            email=str(fb_user.get("email") or ""),
            phone=str(fb_user.get("phone") or ""),
            fallback=identity_key,
        )
        if not candidate_key:
            continue
        firebase_only_keys.append(candidate_key)
        row_identity_by_key[candidate_key] = identity_key

    candidate_keys = sorted(
        (
            set(ats_by_key)
            | set(enhancement_by_key)
            | set(dashboard_by_key)
            | set(firebase_only_keys)
        ) - deleted_candidate_keys
    )
    result_rows: list[CandidateDashboardRow] = []

    for candidate_key in candidate_keys:
        latest_ats = _latest_item_by_datetime(ats_by_key.get(candidate_key, []), "created_at")
        latest_enhancement = _latest_item_by_datetime(
            enhancement_by_key.get(candidate_key, []),
            "candidate_submitted_date",
        )
        grouped_ats_scores = [
            score
            for score in (
                _safe_int(row.get("score"))
                for row in ats_by_key.get(candidate_key, [])
            )
            if score is not None
        ]
        dashboard_detail = dashboard_by_key.get(candidate_key, {})
        fb_user = firebase_by_identity.get(row_identity_by_key.get(candidate_key, ""), {})

        uid = str(
            dashboard_detail.get("uid")
            or fb_user.get("uid")
            or (latest_ats or {}).get("firebase_user_uid")
            or (latest_enhancement or {}).get("candidate_uid")
            or ""
        ).strip()
        name = str(
            dashboard_detail.get("name")
            or fb_user.get("name")
            or (latest_ats or {}).get("firebase_user_name")
            or (latest_ats or {}).get("parsed_candidate_name")
            or (latest_enhancement or {}).get("candidate_name")
            or ""
        ).strip()
        email = str(
            dashboard_detail.get("email")
            or fb_user.get("email")
            or (latest_ats or {}).get("firebase_user_email")
            or (latest_ats or {}).get("parsed_candidate_email")
            or (latest_enhancement or {}).get("candidate_email_address")
            or ""
        ).strip()
        phone = str(
            dashboard_detail.get("phone")
            or fb_user.get("phone")
            or (latest_ats or {}).get("parsed_phone_number")
            or (latest_enhancement or {}).get("phone_number")
            or ""
        ).strip()
        job_role = str(
            dashboard_detail.get("job_role")
            or (latest_ats or {}).get("job_role")
            or ""
        ).strip()
        job_description = str(
            dashboard_detail.get("job_description")
            or (latest_ats or {}).get("job_description")
            or ""
        ).strip()
        latest_resume_source = "ats" if latest_ats else ("enhancement" if latest_enhancement else "")
        resume_id = str(
            dashboard_detail.get("resume_id")
            or (latest_ats or {}).get("submission_id")
            or ""
        ).strip()
        old_resume_submitted_at = str(
            (latest_ats or {}).get("created_at") or ""
        ).strip()
        enhancement_submitted_at = str(
            dashboard_detail.get("enhancement_submitted_at")
            or (latest_enhancement or {}).get("candidate_submitted_date")
            or ""
        ).strip()
        has_enhanced_resume = bool(str(dashboard_detail.get("enhanced_resume_object_key") or dashboard_detail.get("enhanced_resume_name") or "").strip())
        has_enhancement_submission = bool(enhancement_submitted_at)
        maximum_score = str(max(grouped_ats_scores)) if grouped_ats_scores else str(dashboard_detail.get("maximum_score") or "").strip()
        latest_resume_name = str(
            Path(str((latest_ats or {}).get("s3_key") or "")).name or ""
        ).strip()
        latest_resume_download_id = str(
            (latest_ats or {}).get("submission_id") or ""
        ).strip()

        result_rows.append(
            CandidateDashboardRow(
                candidate_key=candidate_key,
                uid=uid,
                resume_id=resume_id,
                name=name,
                email=email,
                phone=phone,
                job_role=job_role,
                job_description=job_description,
                status="ATS Enhancement" if (has_enhancement_submission or has_enhanced_resume) else "ATS Checking",
                ats_analysis_count=len(ats_by_key.get(candidate_key, [])),
                last_score=_safe_int((latest_ats or {}).get("score")),
                old_resume_name=latest_resume_name,
                old_resume_download_id=latest_resume_download_id,
                old_resume_source="ats" if latest_ats else "",
                old_resume_candidate_id="",
                old_resume_submitted_at=old_resume_submitted_at,
                old_resume_submitted_date_display=_format_dashboard_date(old_resume_submitted_at),
                maximum_score=maximum_score,
                enhanced_resume_name=str(dashboard_detail.get("enhanced_resume_name") or "").strip(),
                enhanced_resume_uploaded_at=enhancement_submitted_at,
                enhanced_resume_uploaded_date_display=_format_dashboard_date(enhancement_submitted_at),
                mail_status=str(dashboard_detail.get("mail_status") or "not sent").strip() or "not sent",
                whatsapp_status=str(dashboard_detail.get("whatsapp_status") or "not sent").strip() or "not sent",
                call_by=str(dashboard_detail.get("call_by") or "").strip(),
                payment_status=str(dashboard_detail.get("payment_status") or "not received").strip() or "not received",
                plan=str(dashboard_detail.get("plan") or "").strip(),
                amount_paid=str(dashboard_detail.get("amount_paid") or "").strip(),
                resume_sent=bool(dashboard_detail.get("resume_sent") or False),
                call_status=str(dashboard_detail.get("call_status") or "").strip(),
                remark=str(dashboard_detail.get("remark") or "").strip(),
            )
        )

    result_rows.sort(
        key=lambda row: max(
            _parse_iso_timestamp(str(group_meta_by_key.get(row.candidate_key, {}).get("latest_ats_created_at") or "")),
            _parse_iso_timestamp(row.old_resume_submitted_at),
            _parse_iso_timestamp(row.enhanced_resume_uploaded_at),
        ),
        reverse=True,
    )

    return CandidateDashboardResponse(
        stats=CandidateDashboardStats(
            total_ats_records=ats_total,
            ats_submitted_today=ats_submitted_today,
            total_enhancement_records=total_enhancement_records,
            enhancement_resumes_submitted=enhancement_resumes_submitted,
        ),
        rows=result_rows,
    )


def _decision_payload(ats_analysis: dict[str, Any]) -> tuple[str, float, list[str], list[str]]:
    decision = str(ats_analysis.get("decision", "")).strip().upper()
    if decision not in {"PASS", "BORDERLINE", "FAIL"}:
        score = _safe_float(ats_analysis.get("ats_score", 0.0), 0.0)
        if score >= 0.7:
            decision = "PASS"
        elif score >= 0.5:
            decision = "BORDERLINE"
        else:
            decision = "FAIL"

    confidence = _safe_float(ats_analysis.get("confidence", 0.0), 0.0)
    reasons = [str(item) for item in _coerce_list(ats_analysis.get("reasons")) if str(item).strip()]
    fail_reasons = [str(item) for item in _coerce_list(ats_analysis.get("fail_reasons")) if str(item).strip()]
    return decision, confidence, reasons, fail_reasons


def _score_payload(ats_analysis: dict[str, Any]) -> tuple[int, float | None]:
    score_raw = ats_analysis.get("score")
    if isinstance(score_raw, (int, float)):
        score = int(max(0, min(100, round(float(score_raw)))))
    else:
        score = _percent(ats_analysis.get("ats_score", 0.0))

    percentile_raw = ats_analysis.get("percentile")
    percentile: float | None = None
    if isinstance(percentile_raw, (int, float)):
        percentile = float(max(0.0, min(100.0, float(percentile_raw))))
    else:
        calibration = _coerce_dict(ats_analysis.get("calibration", {}))
        cal_percentile = calibration.get("percentile")
        if isinstance(cal_percentile, (int, float)):
            percentile = float(max(0.0, min(100.0, float(cal_percentile))))

    return score, percentile


def _build_resume_parse_diagnostics(resume_dict: dict[str, Any]) -> dict[str, Any]:
    """Build stable parser diagnostics payload for frontend and streamlit consumers."""
    metadata = _coerce_dict(resume_dict.get("metadata", {}))
    return {
        "pipeline": str(metadata.get("pipeline", "") or ""),
        "parsing_confidence": _safe_float(metadata.get("parsing_confidence", 0.0), 0.0),
        "completeness_score": _safe_float(metadata.get("completeness_score", 0.0), 0.0),
        "section_confidence": _safe_float(metadata.get("section_confidence", 0.0), 0.0),
        "section_confidence_detail": _coerce_dict(metadata.get("section_confidence_detail", {})),
        "llm_field_parse_status": _coerce_dict(metadata.get("llm_field_parse_status", {})),
    }


def _validate_jd_for_scoring(jd_data: dict[str, Any]) -> None:
    required = _coerce_list(jd_data.get("skills_required"))
    optional = _coerce_list(jd_data.get("skills_optional"))
    responsibilities = _coerce_list(jd_data.get("responsibilities"))
    inferred = _coerce_list(jd_data.get("skills_inferred_from_intent"))
    warnings = _coerce_list(jd_data.get("parse_warnings"))

    if not required and not optional and not inferred and not responsibilities:
        warning_text = "; ".join(str(item) for item in warnings if str(item).strip())
        detail = "JD parsing did not extract usable skills or responsibilities for scoring."
        if warning_text:
            detail = f"{detail} warnings={warning_text}"
        raise HTTPException(status_code=422, detail=detail)


def _backfill_sparse_jd_for_scoring(
    jd_data: dict[str, Any] | None,
    *,
    fallback_text: str,
) -> dict[str, Any] | None:
    return prepare_jd_for_scoring(jd_data, fallback_text=fallback_text)


def _dedupe_strings(items: list[str]) -> list[str]:
    deduped: list[str] = []
    seen: set[str] = set()
    for item in items:
        cleaned = str(item or "").strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(cleaned)
    return deduped


def _load_repo_jd_texts() -> list[str]:
    if not REPO_JD_DIR.exists() or not REPO_JD_DIR.is_dir():
        return []

    texts: list[str] = []
    for file_path in sorted(REPO_JD_DIR.glob("*.txt")):
        try:
            raw_text = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raw_text = file_path.read_text(encoding="utf-8", errors="replace")
        if raw_text.strip():
            texts.append(raw_text)
    return texts


def _collect_jd_text_inputs(
    jd_text: str,
    jd_texts: list[str] | None = None,
    *,
    use_repo_jd_library: bool = False,
) -> list[str]:
    # Preserve original JD content exactly; only trim for non-empty checks and dedupe keys.
    inputs: list[str] = []
    seen: set[str] = set()

    def _push(raw: str) -> None:
        marker = str(raw or "").strip()
        if not marker:
            return
        key = marker.lower()
        if key in seen:
            return
        seen.add(key)
        inputs.append(raw)

    _push(jd_text)
    for entry in jd_texts or []:
        _push(str(entry))

    if use_repo_jd_library:
        for repo_jd_text in _load_repo_jd_texts():
            _push(repo_jd_text)

    return inputs


def _build_role_profile_jd_text(role: str) -> str:
    role_key = str(role or "").strip().lower()
    profile = ROLE_PROFILES.get(role_key, {})
    role_title = format_role_profile_label(role_key)
    skills = [str(skill).strip() for skill in profile.get("skills", []) if str(skill).strip()]
    responsibilities = [
        str(item).strip() for item in profile.get("responsibilities", []) if str(item).strip()
    ]

    sections: list[str] = [f"Job Title: {role_title}"]
    if skills:
        sections.append("Required Skills:\n" + "\n".join(f"- {skill}" for skill in skills))
    if responsibilities:
        sections.append("Responsibilities:\n" + "\n".join(f"- {item}" for item in responsibilities))

    return "\n\n".join(sections)


def _normalize_role_profile_lookup(value: str) -> str:
    normalized = re.sub(r"[^a-z0-9+#]+", " ", str(value or "").lower())
    return re.sub(r"\s+", " ", normalized).strip()


def _resolve_role_profile_key(value: str) -> str | None:
    normalized = _normalize_role_profile_lookup(value)
    if not normalized:
        return None

    for role_key in ROLE_PROFILES.keys():
        if _normalize_role_profile_lookup(role_key) == normalized:
            return role_key
        if _normalize_role_profile_lookup(format_role_profile_label(role_key)) == normalized:
            return role_key
    return None


def _should_treat_custom_jd_as_role_hint(jd_text: str, jd_data: dict[str, Any] | None) -> bool:
    text = str(jd_text or "").strip()
    if not text or "\n" in text or len(text.split()) > 6:
        return False
    if not isinstance(jd_data, dict):
        return False

    required = _coerce_list(jd_data.get("skills_required"))
    optional = _coerce_list(jd_data.get("skills_optional"))
    responsibilities = _coerce_list(jd_data.get("responsibilities"))
    return not required and not optional and not responsibilities


def _merge_jd_payloads(jd_text_inputs: list[str]) -> dict[str, Any]:
    if not jd_text_inputs:
        return {}

    all_required: list[str] = []
    all_optional: list[str] = []
    all_responsibilities: list[str] = []
    all_tools: list[str] = []
    all_intent_skills: list[str] = []
    all_intent_clusters: list[dict[str, Any]] = []
    all_warnings: list[str] = []
    merged_importance: dict[str, float] = {}
    seniority_rank = {"unknown": 0, "junior": 1, "senior": 2, "lead": 3}
    merged_seniority = "unknown"

    for index, jd_text_value in enumerate(jd_text_inputs, start=1):
        parsed = parse_job_description(jd_text_value)

        required = [str(item) for item in _coerce_list(parsed.get("skills_required")) if str(item).strip()]
        optional = [str(item) for item in _coerce_list(parsed.get("skills_optional")) if str(item).strip()]
        responsibilities = [
            str(item)
            for item in _coerce_list(parsed.get("responsibilities"))
            if str(item).strip()
        ]
        tools = [str(item) for item in _coerce_list(parsed.get("tools")) if str(item).strip()]
        intent_skills = [
            str(item)
            for item in _coerce_list(parsed.get("skills_inferred_from_intent"))
            if str(item).strip()
        ]
        intent_clusters = [
            _coerce_dict(item)
            for item in _coerce_list(parsed.get("responsibility_intents"))
            if _coerce_dict(item)
        ]
        warnings = [str(item) for item in _coerce_list(parsed.get("parse_warnings")) if str(item).strip()]

        all_required.extend(required)
        all_optional.extend(optional)
        all_responsibilities.extend(responsibilities)
        all_tools.extend(tools)
        all_intent_skills.extend(intent_skills)
        all_intent_clusters.extend(intent_clusters)
        all_warnings.extend([f"jd_{index}: {warning}" for warning in warnings])

        importance_weights = _coerce_dict(parsed.get("importance_weights"))
        for skill, weight in importance_weights.items():
            skill_key = str(skill).strip().lower()
            if not skill_key:
                continue
            weight_value = _safe_float(weight, 0.0)
            if skill_key not in merged_importance or weight_value > merged_importance[skill_key]:
                merged_importance[skill_key] = weight_value

        current_seniority = str(parsed.get("seniority") or "unknown").strip().lower()
        if seniority_rank.get(current_seniority, 0) > seniority_rank.get(merged_seniority, 0):
            merged_seniority = current_seniority

    merged_required = _dedupe_strings(all_required)
    required_keys = {item.lower() for item in merged_required}
    merged_optional = [item for item in _dedupe_strings(all_optional) if item.lower() not in required_keys]
    merged_intent_skills = [
        item for item in _dedupe_strings(all_intent_skills) if item.lower() not in required_keys
    ]
    optional_keys = {item.lower() for item in merged_optional}
    for skill in merged_intent_skills:
        if skill.lower() not in optional_keys:
            merged_optional.append(skill)
            optional_keys.add(skill.lower())

    deduped_clusters: list[dict[str, Any]] = []
    seen_clusters: set[tuple[str, str]] = set()
    for row in all_intent_clusters:
        cluster_name = str(row.get("cluster", "")).strip().lower()
        intent_text = str(row.get("intent", "")).strip().lower()
        if not cluster_name and not intent_text:
            continue
        key = (cluster_name, intent_text)
        if key in seen_clusters:
            continue
        seen_clusters.add(key)
        deduped_clusters.append(row)

    return {
        "skills_required": merged_required,
        "skills_optional": merged_optional,
        "skills_inferred_from_intent": merged_intent_skills,
        "responsibility_intents": deduped_clusters,
        "parse_warnings": _dedupe_strings(all_warnings),
        "importance": merged_importance,
        "importance_weights": merged_importance,
        "responsibilities": _dedupe_strings(all_responsibilities),
        "tools": _dedupe_strings(all_tools),
        "seniority": merged_seniority,
        "raw": "\n\n".join(jd_text_inputs),
        "source_jd_count": len(jd_text_inputs),
        "source_jd_texts": jd_text_inputs,
    }


def _build_scoring_jd_context(
    jd_text: str,
    jd_texts: list[str] | None = None,
    *,
    use_repo_jd_library: bool = False,
) -> dict[str, Any] | None:
    jd_inputs = _collect_jd_text_inputs(
        jd_text,
        jd_texts,
        use_repo_jd_library=use_repo_jd_library,
    )
    if not jd_inputs:
        return None
    if len(jd_inputs) == 1:
        parsed = parse_job_description(jd_inputs[0])
        parsed.update(enrich_jd_context(parsed))
        return prepare_jd_for_scoring(parsed, fallback_text=jd_inputs[0])
    merged = _merge_jd_payloads(jd_inputs)
    merged.update(enrich_jd_context(merged))
    return prepare_jd_for_scoring(merged, fallback_text="\n\n".join(jd_inputs))


def _derive_issues_from_ats(ats_analysis: dict[str, Any]) -> list[IssueItem]:
    issues: list[IssueItem] = []

    evidence = _coerce_dict(ats_analysis.get("evidence", {}))
    skill_alignment = _coerce_dict(evidence.get("skill_alignment", {}))

    missing = _coerce_list(skill_alignment.get("missing"))
    weak = _coerce_list(skill_alignment.get("weak"))

    for item in missing[:3]:
        row = _coerce_dict(item)
        skill = str(row.get("jd_skill", "")).strip()
        if not skill:
            continue
        issues.append(IssueItem(severity="Critical", text=f"Missing required skill evidence for '{skill}'."))

    for item in weak[:3]:
        row = _coerce_dict(item)
        skill = str(row.get("jd_skill", "")).strip()
        if not skill:
            continue
        issues.append(IssueItem(severity="Major", text=f"Weak experience evidence for '{skill}'."))

    rule_engine = _coerce_dict(ats_analysis.get("rule_engine", {}))
    violations = _coerce_list(rule_engine.get("critical_violations"))
    for violation in violations[:3]:
        issues.append(IssueItem(severity="Major", text=str(violation)))

    if not issues:
        issues.append(
            IssueItem(
                severity="Minor",
                text="No major ATS blockers detected. Improve keyword depth and quantified impact.",
            )
        )

    return issues


def _build_breakdown_items(ats_analysis: dict[str, Any]) -> list[BreakdownItem]:
    components = _coerce_dict(ats_analysis.get("components", {}))
    labels = {
        "skill_score": "Skill Match",
        "experience_score": "Experience Match",
        "impact_score": "Impact & Metrics",
        "format_score": "Formatting",
    }

    items: list[BreakdownItem] = []
    for key, label in labels.items():
        if key not in components:
            continue
        items.append(
            BreakdownItem(
                id=key,
                name=label,
                score=_percent(components.get(key, 0)),
                total=100,
                desc=f"Derived from {label.lower()} signals in the backend ATS engine.",
            )
        )
    return items


def _categorize_skills_for_generation(raw_skills: list[str]) -> dict[str, list[str]]:
    categories: dict[str, list[str]] = {
        "programming_languages": [],
        "data_science": [],
        "data_visualization": [],
        "databases": [],
        "tools": [],
    }

    language_tokens = {
        "python", "java", "javascript", "typescript", "c", "c++", "cpp", "c/c++", "c#", "go", "rust", "sql", "pl/sql", "php", "r"
    }
    data_science_tokens = {
        "machine learning", "deep learning", "nlp", "statistics", "statistical", "regression",
        "classification", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch"
    }
    visualization_tokens = {
        "power bi", "tableau", "matplotlib", "seaborn", "plotly", "excel", "dashboard"
    }
    database_tokens = {
        "mysql", "postgresql", "postgres", "mongodb", "sqlite", "oracle", "sql server", "redshift"
    }

    for raw in raw_skills:
        skill = str(raw).strip()
        lowered = skill.lower()
        if not skill:
            continue
        if lowered in language_tokens:
            categories["programming_languages"].append(skill)
        elif any(token in lowered for token in data_science_tokens):
            categories["data_science"].append(skill)
        elif any(token in lowered for token in visualization_tokens):
            categories["data_visualization"].append(skill)
        elif any(token in lowered for token in database_tokens):
            categories["databases"].append(skill)
        else:
            categories["tools"].append(skill)

    for key, values in categories.items():
        deduped: list[str] = []
        seen: set[str] = set()
        for value in values:
            marker = value.lower().strip()
            if not marker or marker in seen:
                continue
            seen.add(marker)
            deduped.append(value)
        categories[key] = deduped

    return categories


def _extract_resume_bullets(text: str) -> list[str]:
    import re

    bullets: list[str] = []
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    current_bullet: list[str] = []
    pending_bullet_start = False

    for line in lines:
        has_year_pattern = bool(re.search(r"\b(19\d{2}|20\d{2})\b", line))

        if line in {"●", "•", "-"}:
            if current_bullet:
                text_value = " ".join(current_bullet).strip()
                if text_value:
                    bullets.append(text_value)
                current_bullet = []
            pending_bullet_start = True
            continue

        if line.startswith(("●", "•", "-")):
            if current_bullet:
                text_value = " ".join(current_bullet).strip()
                if text_value:
                    bullets.append(text_value)
            current_bullet = [line.lstrip("●•- ").strip()]
            pending_bullet_start = False
            continue

        if pending_bullet_start:
            current_bullet = [line]
            pending_bullet_start = False
            continue

        if current_bullet and has_year_pattern:
            text_value = " ".join(current_bullet).strip()
            if text_value:
                bullets.append(text_value)
            current_bullet = []
            continue

        if current_bullet:
            current_bullet.append(line)

    if current_bullet:
        text_value = " ".join(current_bullet).strip()
        if text_value:
            bullets.append(text_value)

    return bullets


def _section_text_to_bullets(section_text: str) -> list[str]:
    lines = [line.strip() for line in section_text.splitlines() if line.strip()]
    bullets: list[str] = []
    for line in lines:
        cleaned = line.lstrip("-•*\t ").strip()
        if cleaned:
            bullets.append(cleaned)
    return bullets


_SKILL_CATEGORY_LABELS = {
    "technical",
    "skills",
    "tools",
    "programming languages",
    "programming language",
    "languages",
    "data science",
    "data visualization",
    "databases",
    "business",
    "management",
    "business and management",
    "business management",
}


_PROJECT_DATE_RANGE_PATTERN = re.compile(
    r"(?:[A-Za-z]{3,9}\s+)?(?:19|20)\d{2}\s*[-–]\s*(?:present|(?:[A-Za-z]{3,9}\s+)?(?:19|20)\d{2})",
    re.IGNORECASE,
)


def _split_project_name_and_duration(raw_name: str) -> tuple[str, str]:
    text = str(raw_name or "").strip()
    if not text:
        return "", ""

    match = _PROJECT_DATE_RANGE_PATTERN.search(text)
    if not match:
        return text, ""

    duration = re.sub(r"\s*[-–]\s*", " - ", match.group(0).strip())
    remainder = (text[: match.start()] + " " + text[match.end() :]).strip(" |-\t")
    cleaned_name = re.sub(r"\s{2,}", " ", remainder).strip()
    return (cleaned_name or text), duration


def _extract_skills_from_section_text(section_text: str) -> list[str]:
    def _split_outside_parentheses(value: str) -> list[str]:
        parts: list[str] = []
        buffer: list[str] = []
        depth = 0
        for ch in value:
            if ch == "(":
                depth += 1
            elif ch == ")" and depth > 0:
                depth -= 1
            if ch in {",", ";", "|"} and depth == 0:
                token = "".join(buffer).strip()
                if token:
                    parts.append(token)
                buffer = []
                continue
            buffer.append(ch)
        tail = "".join(buffer).strip()
        if tail:
            parts.append(tail)
        return parts

    normalized = str(section_text or "")
    normalized = re.sub(r"\r\n?", "\n", normalized)
    normalized = re.sub(r"(?<=[A-Za-z0-9)])\n(?=[A-Za-z0-9])", " ", normalized)

    raw_items = _section_text_to_bullets(normalized)
    skills: list[str] = []
    seen: set[str] = set()
    label_only_tokens = set(_SKILL_CATEGORY_LABELS)
    label_only_tokens.add("business & management")

    def _canonical_label(value: str) -> str:
        return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()

    for item in raw_items:
        line = item.strip()
        if ":" in line:
            left, right = line.split(":", 1)
            if len(left.split()) <= 4:
                line = right.strip()
        parts = _split_outside_parentheses(line)
        for part in parts:
            skill = part.strip().strip("-•*")
            if ":" in skill:
                nested_left, nested_right = skill.split(":", 1)
                if nested_right.strip() and len(nested_left.split()) <= 3:
                    skill = nested_right.strip()
            lowered = skill.lower()
            if not skill or lowered in seen:
                continue
            canonical = _canonical_label(skill)
            if lowered in label_only_tokens or canonical in label_only_tokens:
                continue
            seen.add(lowered)
            skills.append(skill)
    return skills


def _extract_projects_from_lines(project_lines: list[str], max_projects: int = 8) -> list[dict[str, Any]]:
    import re

    projects: list[dict[str, Any]] = []
    current_name = ""
    current_bullets: list[str] = []
    current_meta: list[str] = []

    year_pattern = re.compile(r"\b(?:19|20)\d{2}\b")
    bullet_verb_pattern = re.compile(
        r"^(?:developed|built|implemented|designed|engineered|optimized|conducted|examined|integrated|created|led|delivered)\b",
        re.IGNORECASE,
    )

    def flush_current() -> None:
        nonlocal current_name, current_bullets, current_meta
        name = current_name.strip()
        if name:
            parsed_name, parsed_duration = _split_project_name_and_duration(name)
            bullets = list(current_bullets)
            if not bullets and current_meta:
                bullets = [m for m in current_meta[:2] if m]

            technologies: list[str] = []
            for meta in current_meta:
                if "," not in meta:
                    continue
                cleaned_meta = re.sub(r"^technologies\s*:\s*", "", meta, flags=re.IGNORECASE)
                parts = [part.strip() for part in cleaned_meta.split(",") if part.strip()]
                technologies.extend(parts)

            projects.append(
                {
                    "name": parsed_name,
                    "duration": parsed_duration,
                    "bullets": bullets[:4],
                    "technologies": technologies[:8],
                }
            )

        current_name = ""
        current_bullets = []
        current_meta = []

    for raw in project_lines:
        line = str(raw).strip()
        if not line:
            continue

        is_year_line = bool(_PROJECT_DATE_RANGE_PATTERN.fullmatch(line)) or (
            bool(year_pattern.search(line)) and len(line.split()) <= 3
        )
        is_bullet_line = line.startswith(("-", "•", "*")) or bool(bullet_verb_pattern.match(line))

        if is_bullet_line:
            bullet = line.lstrip("-•* ").strip()
            if bullet:
                current_bullets.append(bullet)
            continue

        if is_year_line:
            if current_name:
                current_meta.append(line)
            continue

        if current_name:
            if current_bullets:
                flush_current()
                if len(projects) >= max_projects:
                    break
                current_name = line
                continue

            current_meta.append(line)
            continue

        current_name = line

    if len(projects) < max_projects and current_name:
        flush_current()

    return projects[:max_projects]


def _is_noisy_experience_line(value: str) -> bool:
    line = str(value or "").strip()
    if not line:
        return False
    if line.startswith(("-", "•", "*")):
        return True
    if line.endswith("."):
        return True
    if len(line.split()) > 12:
        return True
    return bool(
        re.match(
            r"^(accomplished|achieved|developed|implemented|engineered|orchestrated|streamlined|"
            r"spearheaded|managed|led|delivered|optimized|scaled)\b",
            line,
            re.IGNORECASE,
        )
    )


def _section_experience_is_usable(rows: list[dict[str, Any]]) -> bool:
    if not rows:
        return False

    usable = 0
    for row in rows:
        title = str(row.get("title", "") or "").strip()
        company = str(row.get("company", "") or "").strip()
        if not title or _is_noisy_experience_line(title):
            continue
        if company and _is_noisy_experience_line(company):
            continue
        usable += 1

    minimum_required = max(1, len(rows) // 2)
    return usable >= minimum_required


def _extract_experience_from_section_text(section_text: str) -> list[dict[str, Any]]:
    import re

    lines = [line.strip() for line in str(section_text or "").splitlines() if line.strip()]
    if not lines:
        return []

    date_range_pattern = re.compile(
        r"^(?:[A-Za-z]{3,9}\s+)?(?:19|20)\d{2}\s*[-–]\s*(?:present|(?:[A-Za-z]{3,9}\s+)?(?:19|20)\d{2})$",
        re.IGNORECASE,
    )

    def _split_title_company(header: str) -> tuple[str, str]:
        clean = str(header or "").strip().strip("|- ")
        if not clean:
            return "", ""
        if "|" in clean:
            parts = [p.strip() for p in clean.split("|") if p.strip()]
            if len(parts) >= 2:
                return parts[0], parts[1]
            return clean, ""
        parts = [p.strip() for p in clean.split(",") if p.strip()]
        if len(parts) >= 2:
            return ", ".join(parts[:-1]), parts[-1]
        return clean, ""

    entries: list[dict[str, Any]] = []
    i = 0
    while i < len(lines):
        title_line = lines[i]
        if i + 1 >= len(lines) or not date_range_pattern.match(lines[i + 1]):
            i += 1
            continue

        duration = lines[i + 1]
        parsed_title, parsed_company = _split_title_company(title_line)
        company = lines[i + 2] if i + 2 < len(lines) and not date_range_pattern.match(lines[i + 2]) else ""
        location = lines[i + 3] if i + 3 < len(lines) and not date_range_pattern.match(lines[i + 3]) else ""

        if _is_noisy_experience_line(company):
            company = ""
        if _is_noisy_experience_line(location):
            location = ""

        row: dict[str, Any] = {
            "title": parsed_title or title_line,
            "company": parsed_company or company,
            "duration": duration,
            "bullets": [],
        }
        if location:
            row["location"] = location
        entries.append(row)

        i += 4 if location else 3

    return entries


def _display_section_name(section_name: str) -> str:
    mapping = {
        "achievements": "Achievements",
        "awards": "Awards",
        "certifications": "Certifications",
        "leadership": "Leadership",

        "publications": "Publications",
        "languages": "Languages",
        "interests": "Interests",
        "summary": "Professional Summary",
    }
    lowered = section_name.strip().lower().replace("_", " ")
    if lowered in mapping:
        return mapping[lowered]
    return " ".join(part.capitalize() for part in lowered.split()) if lowered else "Additional Information"


def _should_omit_summary_for_recent_undergrad(
    education_text: str,
    experience_rows: list[dict[str, Any]],
) -> bool:
    """Return True when summary should be removed for recent undergrad low-experience profiles."""
    normalized_education = str(education_text or "").strip().lower()
    if not normalized_education:
        return False

    undergraduate_markers = (
        "b.tech",
        "btech",
        "b.e",
        "bachelor",
        "undergraduate",
        "b.sc",
        "bca",
    )
    graduate_markers = ("m.tech", "mtech", "master", "mba", "phd", "doctorate")

    if not any(marker in normalized_education for marker in undergraduate_markers):
        return False
    if any(marker in normalized_education for marker in graduate_markers):
        return False

    current_year = datetime.now().year
    education_years = [int(y) for y in re.findall(r"\b((?:19|20)\d{2})\b", normalized_education)]
    is_recent_education = (
        "present" in normalized_education
        or "current" in normalized_education
        or any(year >= current_year - 2 for year in education_years)
    )
    if not is_recent_education:
        return False

    meaningful_experience = [
        row
        for row in experience_rows
        if str(row.get("title", "") or "").strip() or str(row.get("company", "") or "").strip()
    ]
    if len(meaningful_experience) <= 2:
        return True

    total_years = 0.0
    for row in meaningful_experience:
        duration = str(row.get("duration", "") or "").lower()
        years = [int(y) for y in re.findall(r"\b((?:19|20)\d{2})\b", duration)]
        if not years:
            continue
        start_year = min(years)
        end_year = current_year if "present" in duration else max(years)
        if end_year < start_year:
            continue
        total_years += float(end_year - start_year + 1)

    return total_years <= 2.5


def _resume_data_to_generation_input(resume_data: dict[str, Any], fallback_name: str) -> dict[str, Any]:
    entities = _coerce_dict(resume_data.get("entities", {}))
    sections = _coerce_dict(resume_data.get("sections", {}))
    contact = _coerce_dict(entities.get("contact", {}))

    def _extract_candidate_name() -> str:
        direct_name = str(contact.get("name") or "").strip()
        if direct_name:
            return direct_name

        raw_text = str(resume_data.get("raw_text", "") or "")
        for raw_line in raw_text.splitlines()[:8]:
            line = raw_line.strip()
            if not line:
                continue
            if re.search(r"@|https?://|www\.|\+?\d[\d\s().-]{7,}", line, re.IGNORECASE):
                continue
            if len(line.split()) > 5:
                continue
            if any(token in line.lower() for token in ("linkedin", "github", "portfolio", "email")):
                continue
            return line

        cleaned_fallback = str(fallback_name or "").replace("_", " ").replace("-", " ").strip()
        return cleaned_fallback or "Candidate"

    name = _extract_candidate_name()

    parsed_experience = _coerce_list(entities.get("experience", []))

    def _duration_from_experience_row(row: dict[str, Any]) -> str:
        explicit = str(row.get("duration") or row.get("date") or row.get("tenure") or "").strip()
        if explicit:
            return re.sub(r"\s*-\s*", " - ", explicit)

        date_ranges = row.get("date_ranges", [])
        if isinstance(date_ranges, list):
            for item in date_ranges:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    start = str(item[0]).strip()
                    end = str(item[1]).strip()
                    if start and end:
                        return f"{start} - {end}"
                if isinstance(item, str):
                    text = item.strip()
                    if text:
                        return re.sub(r"\s*-\s*", " - ", text)

        years = row.get("years", [])
        if isinstance(years, list):
            year_tokens = [str(y).strip() for y in years if str(y).strip()]
            if len(year_tokens) >= 2:
                start = year_tokens[0]
                end = year_tokens[-1]
                return f"{start} - {end}"
            if len(year_tokens) == 1:
                return year_tokens[0]

        return ""

    def _location_from_experience_row(row: dict[str, Any]) -> str:
        return str(
            row.get("location")
            or row.get("city")
            or row.get("state")
            or row.get("country")
            or row.get("place")
            or ""
        ).strip()

    experience: list[dict[str, Any]] = []
    for item in parsed_experience:
        row = _coerce_dict(item)
        bullets_raw = _coerce_list(row.get("bullets", []))
        bullets = [str(b).strip() for b in bullets_raw if str(b).strip()][:4]
        company = str(
            row.get("company")
            or row.get("company_name")
            or row.get("organization")
            or row.get("employer")
            or ""
        ).strip()
        experience.append(
            {
                "title": str(row.get("role") or row.get("title") or "Professional Experience"),
                "company": company,
                "duration": _duration_from_experience_row(row),
                "location": _location_from_experience_row(row),
                "bullets": bullets,
            }
        )

    section_experience = _extract_experience_from_section_text(str(sections.get("experience") or ""))
    if section_experience and _section_experience_is_usable(section_experience):
        if len(section_experience) > len(experience) or any(not str(row.get("company", "")).strip() for row in experience):
            existing_by_title = {
                str(row.get("title", "")).strip().lower(): row
                for row in experience
                if str(row.get("title", "")).strip()
            }
            merged: list[dict[str, Any]] = []
            for row in section_experience:
                title_key = str(row.get("title", "")).strip().lower()
                original = existing_by_title.get(title_key, {})
                original_bullets = _coerce_list(original.get("bullets", []))
                hydrated = dict(row)
                hydrated["bullets"] = [str(b).strip() for b in original_bullets if str(b).strip()][:4]
                merged.append(hydrated)
            experience = merged

    # Preserve source truth: if resume has no experience section/data, keep it empty.

    parsed_projects = _coerce_list(entities.get("projects", []))
    projects: list[dict[str, Any]] = []
    if parsed_projects and all(isinstance(item, str) for item in parsed_projects):
        projects = _extract_projects_from_lines(
            [str(item) for item in parsed_projects],
            max_projects=20,
        )
    else:
        for item in parsed_projects:
            row = _coerce_dict(item)
            proj_bullets_raw = _coerce_list(row.get("bullets", []))
            proj_bullets = [str(b).strip() for b in proj_bullets_raw if str(b).strip()][:4]
            if not proj_bullets and row.get("description"):
                proj_bullets = [str(row.get("description", "")).strip()]
            if not proj_bullets and row.get("text"):
                maybe_text = str(row.get("text", "")).strip()
                if maybe_text:
                    proj_bullets = [maybe_text]
            technologies = [str(t).strip() for t in _coerce_list(row.get("technologies", []))]
            project_name = str(
                row.get("name")
                or row.get("title")
                or row.get("project")
                or row.get("text")
                or ""
            ).strip()
            explicit_duration = str(row.get("duration") or row.get("date") or row.get("dates") or "").strip()
            if "|" in project_name:
                parts = [p.strip() for p in project_name.split("|") if p.strip()]
                if parts:
                    project_name = parts[0]
                if len(parts) > 1 and not technologies:
                    technologies = [p.strip() for p in re.split(r",|/", parts[1]) if p.strip()]
            project_name, derived_duration = _split_project_name_and_duration(project_name)
            project_duration = explicit_duration or derived_duration
            if not project_name:
                continue
            projects.append(
                {
                    "name": project_name,
                    "duration": project_duration,
                    "bullets": proj_bullets,
                    "technologies": [t for t in technologies if t],
                }
            )

    if not projects:
        project_section_text = str(sections.get("projects") or sections.get("project") or "")
        fallback_projects = _extract_projects_from_lines(project_section_text.splitlines(), max_projects=20)
        if fallback_projects:
            projects = fallback_projects

    raw_skills: list[str] = []

    def _collect_skill_names() -> list[str]:
        collected: list[str] = []
        skills_value = entities.get("skills", [])

        if isinstance(skills_value, dict):
            category_label_tokens = set(_SKILL_CATEGORY_LABELS)
            for key, value in cast(dict[str, Any], skills_value).items():
                key_text = str(key).strip()
                key_canonical = re.sub(r"[^a-z0-9]+", " ", key_text.lower()).strip()
                if (
                    key_text
                    and isinstance(value, dict)
                    and any(metric_key in value for metric_key in ("score", "frequency", "weight", "count"))
                    and key_canonical not in category_label_tokens
                ):
                    collected.append(key_text)
                if isinstance(value, dict):
                    nested_name = str(value.get("name") or value.get("skill") or "").strip()
                    if nested_name:
                        collected.append(nested_name)
                elif isinstance(value, list):
                    for nested in cast(list[Any], value):
                        if isinstance(nested, dict):
                            nested_name = str(nested.get("name") or nested.get("skill") or "").strip()
                            if nested_name:
                                collected.append(nested_name)
                        else:
                            nested_text = str(nested).strip()
                            if nested_text:
                                collected.append(nested_text)
                elif isinstance(value, str):
                    collected.extend(part.strip() for part in value.split(",") if part.strip())
        elif isinstance(skills_value, list):
            for item in cast(list[Any], skills_value):
                if isinstance(item, dict):
                    candidate = str(item.get("name") or item.get("skill") or "").strip()
                    if candidate:
                        collected.append(candidate)
                else:
                    text_value = str(item).strip()
                    if text_value:
                        collected.append(text_value)

        skill_names = entities.get("skill_names", [])
        if isinstance(skill_names, list):
            collected.extend(str(s).strip() for s in skill_names if str(s).strip())

        deduped: list[str] = []
        seen: set[str] = set()
        for skill in collected:
            key = skill.lower()
            if key in seen:
                continue
            seen.add(key)
            deduped.append(skill)
        return deduped

    section_skills = _extract_skills_from_section_text(str(sections.get("skills") or ""))
    if section_skills:
        raw_skills = section_skills
    else:
        raw_skills = _collect_skill_names()
        if raw_skills:
            raw_text_lower = str(resume_data.get("raw_text", "") or "").lower()
            filtered = [s for s in raw_skills if str(s).strip().lower() in raw_text_lower]
            if filtered:
                raw_skills = filtered

    cleaned_skills: list[str] = []
    for skill in raw_skills:
        canonical = re.sub(r"[^a-z0-9]+", " ", str(skill).lower()).strip()
        if canonical in _SKILL_CATEGORY_LABELS:
            continue
        cleaned_skills.append(str(skill))
    raw_skills = cleaned_skills

    skills_map = _categorize_skills_for_generation([s for s in raw_skills if s])

    education = str(sections.get("education") or entities.get("education") or "Education details available on request").strip()
    summary = str(sections.get("summary") or "").strip()
    certifications = []
    for item in _coerce_list(entities.get("certifications", [])):
        if isinstance(item, dict):
            cert_text = " | ".join(
                str(item.get(key) or "").strip()
                for key in ("name", "issuer", "year")
                if str(item.get(key) or "").strip()
            )
            if cert_text:
                certifications.append(cert_text)
            continue
        text = str(item).strip()
        if text:
            certifications.append(text)
    raw_resume_text = str(resume_data.get("raw_text", "") or "")
    context_enrichment = enrich_resume_context(raw_resume_text, raw_skills)

    if _should_omit_summary_for_recent_undergrad(education, experience):
        summary = ""

    core_section_names = {
        "contact",
        "experience",
        "projects",
        "education",
        "skills",
        "certifications",
        "summary",
        "unclassified",
    }
    additional_sections: list[dict[str, Any]] = []
    for section_name, section_text in sections.items():
        if section_name in core_section_names:
            continue
        bullets = _section_text_to_bullets(str(section_text))
        if not bullets:
            continue
        additional_sections.append(
            {
                "title": _display_section_name(section_name),
                "body": str(section_text).strip(),
                "bullets": bullets,
            }
        )

    target_role = str(experience[0].get("title", "")).strip() if experience else ""
    if not target_role:
        target_role = "Target Role"

    return {
        "name": name,
        "contact": {
            "location": str(contact.get("location") or "").strip(),
            "email": str(contact.get("email") or "").strip(),
            "phone": str(contact.get("phone") or "").strip(),
            "linkedin": str(contact.get("linkedin") or "").strip(),
            "github": str(contact.get("github") or "").strip(),
        },
        "target_role": target_role,
        "education": education,
        "summary": summary,
        "skills": skills_map,
        "projects": projects,
        "experience": experience,
        "certifications": certifications[:5],
        "additional_sections": additional_sections,
        "raw_resume_text": raw_resume_text,
        "resume_sections_raw": {str(k): str(v) for k, v in sections.items()},
        "parsed_skills_flat": raw_skills,
        "context_enrichment": context_enrichment,
        "generation_input_mode": "raw_text_plus_hints_v2",
        "extra_context": "Generated from uploaded resume for ATS optimization.",
    }


def _persist_enhancement_submission(**kwargs: Any) -> Any:
    store = EnhancementSubmissionStore.from_env()
    return store.persist_submission(**kwargs)


def _persist_iiitb_candidate_submission(**kwargs: Any) -> Any:
    store = IiitbCandidateDetailsStore.from_env()
    return store.persist_submission(**kwargs)


def _persist_krutanic_candidate_submission(**kwargs: Any) -> Any:
    store = KrutanicCandidateDetailsStore.from_env()
    return store.persist_submission(**kwargs)


def _fetch_krutanic_linkedin_profile_snapshot(linkedin_profile_link: str) -> dict[str, Any]:
    cleaned_linkedin_url = str(linkedin_profile_link or "").strip()
    if not cleaned_linkedin_url:
        return {
            "status": "",
            "error": "",
            "fetched_at": "",
            "data": {},
        }

    try:
        result = fetch_linkedin_profile(cleaned_linkedin_url)
        return {
            "status": "fetched",
            "error": "",
            "fetched_at": datetime.now(timezone.utc).astimezone(DISPLAY_TIMEZONE).strftime("%Y-%m-%d %H:%M IST"),
            "data": result.profile_data,
        }
    except Exception as exc:
        logger.warning("Apify LinkedIn fetch failed for Krutanic submission %s: %s", cleaned_linkedin_url, exc)
        return {
            "status": "failed",
            "error": str(exc),
            "fetched_at": "",
            "data": {},
        }


def _iiitb_dashboard_candidates(limit: int) -> list[dict[str, Any]]:
    iiitb_store = IiitbCandidateDetailsStore.from_env()
    if not iiitb_store.is_configured():
        return []

    rows = iiitb_store.list_submissions(limit=limit)
    for row in rows:
        row["candidate_submitted_date"] = str(row.get("submitted_date") or "").strip()
        row["ats_score"] = None
    return rows


def _krutanic_dashboard_candidates(limit: int) -> list[dict[str, Any]]:
    krutanic_store = KrutanicCandidateDetailsStore.from_env()
    if not krutanic_store.is_configured():
        return []

    rows = krutanic_store.list_submissions(limit=limit)
    for row in rows:
        row["candidate_submitted_date"] = str(row.get("submitted_date") or "").strip()
        row["ats_score"] = None
    return rows


def _try_persist_ats_submission(**kwargs: Any) -> Any:
    store = AtsSubmissionStore.from_env()
    return store.persist_submission(**kwargs)


def _download_response(filename: str, content_type: str, body: bytes) -> Response:
    safe_filename = Path(filename or "resume").name or "resume"
    headers = {"Content-Disposition": f'attachment; filename="{safe_filename}"'}
    return Response(content=body, media_type=content_type or "application/octet-stream", headers=headers)


class SubscribeRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=320)


class SubscribeResponse(BaseModel):
    ok: bool
    message: str


@app.get(f"/api/{API_VERSION}/health", response_model=HealthResponse)
def health_v1() -> HealthResponse:
    return HealthResponse(status="ok", version=API_VERSION)


@app.post(
    f"/api/{API_VERSION}/linkedin/profile-fetch",
    response_model=LinkedinProfileFetchResponse,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
def linkedin_profile_fetch_v1(payload: LinkedinProfileFetchRequest) -> LinkedinProfileFetchResponse:
    linkedin_profile_url = str(payload.linkedin_profile_url or "").strip()
    if not linkedin_profile_url:
        raise HTTPException(status_code=400, detail="LinkedIn profile URL is required")

    try:
        result = fetch_linkedin_profile(linkedin_profile_url)
        return LinkedinProfileFetchResponse(
            ok=True,
            requested_url=result.requested_url,
            normalized_url=result.normalized_url,
            profile_data=result.profile_data,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Failed to fetch LinkedIn profile via Apify")
        raise HTTPException(status_code=500, detail=f"Failed to fetch LinkedIn profile: {exc}") from exc


@app.post(
    f"/api/{API_VERSION}/subscribe",
    response_model=SubscribeResponse,
)
def subscribe_newsletter_v1(payload: SubscribeRequest) -> SubscribeResponse:
    logger.info(f"New newsletter subscription: {payload.email}")
    # In a full implementation, you would save this to the database.
    # For now, we will just return success.
    return SubscribeResponse(ok=True, message="Subscribed successfully")


@app.get(f"/api/{API_VERSION}/dashboard/auth/session", response_model=DashboardAuthResponse)
def dashboard_auth_session_v1(
    session_token: str | None = Cookie(default=None, alias=DASHBOARD_AUTH_COOKIE_NAME),
) -> DashboardAuthResponse:
    return _dashboard_auth_state(session_token)


@app.post(
    f"/api/{API_VERSION}/dashboard/auth/login",
    response_model=DashboardAuthResponse,
    responses={401: {"model": ErrorResponse}},
)
def dashboard_auth_login_v1(payload: DashboardAuthRequest, response: Response) -> DashboardAuthResponse:
    email = payload.email.strip().lower()
    if not _dashboard_auth_matches(email, payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = _create_dashboard_session_token(email)
    response.set_cookie(
        key=DASHBOARD_AUTH_COOKIE_NAME,
        value=token,
        httponly=True,
        max_age=DASHBOARD_AUTH_TTL_SECONDS,
        samesite="lax",
        secure=_dashboard_cookie_secure(),
        path="/",
    )
    return DashboardAuthResponse(ok=True, authenticated=True, email=email)


@app.post(f"/api/{API_VERSION}/dashboard/auth/logout", response_model=DashboardAuthResponse)
def dashboard_auth_logout_v1(response: Response) -> DashboardAuthResponse:
    response.delete_cookie(
        key=DASHBOARD_AUTH_COOKIE_NAME,
        path="/",
        samesite="lax",
    )
    return DashboardAuthResponse(ok=True, authenticated=False, email=None)


@app.post(
    f"/api/{API_VERSION}/analytics/engagement",
    response_model=EngagementEventResponse,
    status_code=202,
)
def track_engagement_v1(payload: EngagementEventRequest) -> EngagementEventResponse:
    received_at = datetime.now(timezone.utc)
    engagement_tracker.track(
        EngagementEvent(
            event_name=payload.event_name,
            page_path=payload.page_path,
            route_group=payload.route_group,
            session_id=payload.session_id,
            occurred_at=_parse_iso_timestamp(payload.occurred_at),
            company_slug=payload.company_slug,
            referrer=payload.referrer,
            metadata=payload.metadata,
        )
    )
    return EngagementEventResponse(ok=True, received_at=received_at.isoformat())


@app.post(
    f"/api/{API_VERSION}/parse/jd",
    response_model=ParseJDResponse,
    responses={422: {"model": ErrorResponse}},
)
def parse_jd_v1(payload: ParseJDRequest) -> ParseJDResponse:
    jd_inputs = _collect_jd_text_inputs(
        payload.jd_text,
        payload.jd_texts,
        use_repo_jd_library=payload.use_repo_jd_library,
    )
    if not jd_inputs:
        raise HTTPException(status_code=400, detail="Provide at least one JD text in jd_text or jd_texts")

    if len(jd_inputs) == 1:
        parsed = parse_job_description(jd_inputs[0])
    else:
        parsed = _merge_jd_payloads(jd_inputs)

    parsed.update(enrich_jd_context(parsed))

    return ParseJDResponse(ok=True, jd_analysis=parsed)


@app.get(
    f"/api/{API_VERSION}/role-profiles",
    response_model=RoleProfileListResponse,
)
def role_profiles_v1() -> RoleProfileListResponse:
    return RoleProfileListResponse(
        ok=True,
        roles=[RoleProfileOption(**item) for item in list_role_profile_options()],
    )


@app.get(
    f"/api/{API_VERSION}/role-profile-jd",
    response_model=RoleProfileJDResponse,
    responses={400: {"model": ErrorResponse}},
)
def role_profile_jd_v1(role: str = Query(..., min_length=1)) -> RoleProfileJDResponse:
    role_value = str(role or "").strip()
    if not role_value:
        raise HTTPException(status_code=400, detail="Role is required")

    jd_text = _build_role_profile_jd_text(role_value)
    return RoleProfileJDResponse(ok=True, role=role_value, jd_text=jd_text)


@app.post(
    f"/api/{API_VERSION}/parse/resume",
    response_model=ParseResumeResponse,
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
async def parse_resume_v1(
    resume_file: UploadFile = File(...),
) -> ParseResumeResponse:
    parser = ResumeParser()
    temp_path: Path | None = None
    suffix = _validate_extension(resume_file)

    try:
        temp_path = await _write_upload_to_temp(resume_file, suffix)
        parsed = parser.parse_file(temp_path, enable_section_llm=PARSER_SECTION_LLM_ENABLED)
        return ParseResumeResponse(
            ok=True,
            filename=resume_file.filename or "resume",
            resume_analysis=parsed.to_dict(),
        )
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)

@app.post(
    f"/api/{API_VERSION}/improve/submit",
    response_model=ImproveSubmitResponse,
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def improve_submit_v1(
    candidate_name: str = Form(...),
    candidate_email_address: str = Form(...),
    phone_number: str = Form(default=""),
    job_role: str = Form(default=""),
    linkedin_profile_link: str = Form(default=""),
    candidate_uid: str = Form(default=""),
    company_slug: str = Form(default=""),
    aadhar_card_number: str = Form(default=""),
    pan_card_number: str = Form(default=""),
    passport_number: str = Form(default=""),
    resume_file: UploadFile = File(...),
    aadhar_card_file: UploadFile | None = File(default=None),
    pan_card_file: UploadFile | None = File(default=None),
    tenth_marksheet_file: UploadFile | None = File(default=None),
    twelfth_marksheet_file: UploadFile | None = File(default=None),
    university_marksheet_file: UploadFile | None = File(default=None),
) -> ImproveSubmitResponse:
    temp_path: Path | None = None
    temp_supporting_paths: list[Path] = []
    suffix = _validate_extension(resume_file)

    try:
        temp_path = await _write_upload_to_temp(resume_file, suffix)
        normalized_company_slug = company_slug.strip().lower()
        if normalized_company_slug == IIITB_COMPANY_SLUG:
            required_text_fields = {
                "job_role": job_role.strip(),
                "aadhar_card_number": aadhar_card_number.strip(),
                "pan_card_number": pan_card_number.strip(),
                "passport_number": passport_number.strip(),
            }
            missing_text_fields = [field_name for field_name, value in required_text_fields.items() if not value]
            if missing_text_fields:
                joined = ", ".join(missing_text_fields)
                raise HTTPException(status_code=400, detail=f"Missing required IIITB fields: {joined}")

            required_uploads = {
                "aadhar_card": aadhar_card_file,
                "pan_card": pan_card_file,
                "tenth-marksheet": tenth_marksheet_file,
                "twelfth-marksheet": twelfth_marksheet_file,
                "university-marksheet": university_marksheet_file,
            }
            missing_uploads = [field_name for field_name, upload in required_uploads.items() if upload is None]
            if missing_uploads:
                joined = ", ".join(missing_uploads)
                raise HTTPException(status_code=400, detail=f"Missing required IIITB document uploads: {joined}")

            files: dict[str, dict[str, Any]] = {
                "resume": {
                    "file_path": temp_path,
                    "original_filename": resume_file.filename or f"resume{suffix}",
                    "content_type": resume_file.content_type,
                }
            }
            for document_key, upload in required_uploads.items():
                if upload is None:
                    continue
                document_suffix = _validate_iiitb_document_extension(upload)
                document_temp_path = await _write_upload_to_temp(upload, document_suffix)
                temp_supporting_paths.append(document_temp_path)
                files[document_key] = {
                    "file_path": document_temp_path,
                    "original_filename": upload.filename or f"{document_key}{document_suffix}",
                    "content_type": upload.content_type,
                }

            stored = _persist_iiitb_candidate_submission(
                candidate_name=candidate_name,
                candidate_email_address=candidate_email_address,
                phone_number=phone_number,
                job_role=job_role,
                candidate_uid=candidate_uid,
                passport_number=passport_number,
                aadhar_card_number=aadhar_card_number,
                pan_card_number=pan_card_number,
                files=files,
            )
        elif normalized_company_slug == KRUTANIC_COMPANY_SLUG:
            if not job_role.strip():
                raise HTTPException(status_code=400, detail="Missing required Krutanic field: job_role")
            linkedin_profile_snapshot = _fetch_krutanic_linkedin_profile_snapshot(linkedin_profile_link)
            stored = _persist_krutanic_candidate_submission(
                candidate_name=candidate_name,
                candidate_email_address=candidate_email_address,
                phone_number=phone_number,
                job_role=job_role,
                linkedin_profile_link=linkedin_profile_link,
                linkedin_profile_data=linkedin_profile_snapshot["data"],
                linkedin_profile_status=linkedin_profile_snapshot["status"],
                linkedin_profile_fetched_at=linkedin_profile_snapshot["fetched_at"],
                linkedin_profile_error=linkedin_profile_snapshot["error"],
                candidate_uid=candidate_uid,
                file_path=temp_path,
                original_filename=resume_file.filename or f"resume{suffix}",
                content_type=resume_file.content_type,
            )
        else:
            stored = _persist_enhancement_submission(
                file_path=temp_path,
                original_filename=resume_file.filename or f"resume{suffix}",
                content_type=resume_file.content_type,
                candidate_name=candidate_name,
                candidate_email_address=candidate_email_address,
                phone_number=phone_number,
                candidate_uid=candidate_uid,
            )

        if stored is None:
            raise HTTPException(status_code=500, detail="Enhancement submission storage is not configured")

        return ImproveSubmitResponse(
            ok=True,
            candidate_id=stored.candidate_id,
            bucket_name=stored.bucket_name,
            object_key=stored.object_key,
            resume_link=stored.resume_link,
            candidate_submitted_date=stored.candidate_submitted_date,
            linkedin_profile_status=linkedin_profile_snapshot["status"] if normalized_company_slug == KRUTANIC_COMPANY_SLUG else "",
            linkedin_profile_error=linkedin_profile_snapshot["error"] if normalized_company_slug == KRUTANIC_COMPANY_SLUG else "",
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to submit resume: {exc}") from exc
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)
        for supporting_path in temp_supporting_paths:
            if supporting_path.exists():
                supporting_path.unlink(missing_ok=True)


@app.get(
    f"/api/{API_VERSION}/improve/submissions",
    response_model=CandidateSubmissionsResponse,
    responses={500: {"model": ErrorResponse}},
)
def improve_submissions_v1(
    limit: int = Query(default=200, ge=1, le=1000),
    company_slug: str = Query(default="", max_length=80),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> CandidateSubmissionsResponse:
    try:
        if company_slug.strip().lower() == IIITB_COMPANY_SLUG:
            return CandidateSubmissionsResponse(
                candidates=[CandidateSubmissionItem(**row) for row in _iiitb_dashboard_candidates(limit)]
            )
        if company_slug.strip().lower() == KRUTANIC_COMPANY_SLUG:
            return CandidateSubmissionsResponse(
                candidates=[CandidateSubmissionItem(**row) for row in _krutanic_dashboard_candidates(limit)]
            )
        store = EnhancementSubmissionStore.from_env()
        return CandidateSubmissionsResponse(
            candidates=[CandidateSubmissionItem(**row) for row in store.list_submissions(limit=limit)]
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to load enhancement submissions: {exc}") from exc


@app.get(
    f"/api/{API_VERSION}/improve/download",
    responses={404: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
def improve_download_v1(
    candidate_id: str = Query(..., min_length=1),
    company_slug: str = Query(default="", max_length=80),
    document_key: str = Query(default="resume", max_length=80),
    inline: bool = Query(default=False),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> Response:
    try:
        if company_slug.strip().lower() == IIITB_COMPANY_SLUG or candidate_id.startswith("iiitb_"):
            store = IiitbCandidateDetailsStore.from_env()
            download = store.download_submission(candidate_id, document_key=document_key)
            if download is None:
                raise HTTPException(status_code=404, detail=f"IIITB document not found for candidate_id={candidate_id}")
            disposition = "inline" if inline else "attachment"
            headers = {"Content-Disposition": f'{disposition}; filename="{Path(download.filename).name or "resume"}"'}
            return Response(content=download.body, media_type=download.content_type or "application/octet-stream", headers=headers)
        if company_slug.strip().lower() == KRUTANIC_COMPANY_SLUG or candidate_id.startswith("krutanic_"):
            store = KrutanicCandidateDetailsStore.from_env()
            download = store.download_submission(candidate_id)
            if download is None:
                raise HTTPException(status_code=404, detail=f"Krutanic resume not found for candidate_id={candidate_id}")
            disposition = "inline" if inline else "attachment"
            headers = {"Content-Disposition": f'{disposition}; filename="{Path(download.filename).name or "resume"}"'}
            return Response(content=download.body, media_type=download.content_type or "application/octet-stream", headers=headers)
        store = EnhancementSubmissionStore.from_env()
        download = store.download_submission(candidate_id)
        if download is None:
            raise HTTPException(status_code=404, detail=f"Candidate resume not found for candidate_id={candidate_id}")
        disposition = "inline" if inline else "attachment"
        headers = {"Content-Disposition": f'{disposition}; filename="{Path(download.filename).name or "resume"}"'}
        return Response(content=download.body, media_type=download.content_type or "application/octet-stream", headers=headers)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to download enhancement resume: {exc}") from exc


@app.get(
    f"/api/{API_VERSION}/ats/submissions",
    response_model=AtsStoredSubmissionsResponse,
    responses={500: {"model": ErrorResponse}},
)
def ats_submissions_v1(
    limit: int = Query(default=200, ge=1, le=1000),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> AtsStoredSubmissionsResponse:
    try:
        store = AtsSubmissionStore.from_env()
        return AtsStoredSubmissionsResponse(submissions=store.list_submissions(limit=limit))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to load ATS submissions: {exc}") from exc


@app.get(
    f"/api/{API_VERSION}/ats/download",
    responses={404: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
def ats_download_v1(
    submission_id: str = Query(..., min_length=1),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> Response:
    try:
        store = AtsSubmissionStore.from_env()
        download = store.download_submission(submission_id)
        if download is None:
            raise HTTPException(status_code=404, detail=f"ATS resume not found for submission_id={submission_id}")
        return _download_response(download.filename, download.content_type, download.body)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to download ATS resume: {exc}") from exc


@app.get(
    f"/api/{API_VERSION}/candidate-dashboard",
    response_model=CandidateDashboardResponse,
    responses={500: {"model": ErrorResponse}},
)
def candidate_dashboard_v1(
    limit: int = Query(default=500, ge=1, le=2000),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> CandidateDashboardResponse:
    try:
        return _build_candidate_dashboard_payload(limit=limit)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to load candidate dashboard data: {exc}") from exc


@app.put(
    f"/api/{API_VERSION}/candidate-dashboard/{{candidate_key}}",
    response_model=CandidateDashboardRow,
    responses={500: {"model": ErrorResponse}},
)
def update_candidate_dashboard_v1(
    candidate_key: str,
    payload: CandidateDashboardUpdateRequest,
    _auth_email: str = Depends(_require_dashboard_auth),
) -> CandidateDashboardRow:
    try:
        store = CandidateDashboardStore.from_env()
        if not store.is_configured():
            raise HTTPException(status_code=500, detail="Candidate dashboard storage is not configured")

        saved = store.save_detail(
            candidate_key,
            {
                "resume_id": payload.resume_id.strip(),
                "uid": payload.uid.strip(),
                "name": payload.name.strip(),
                "email": payload.email.strip(),
                "phone": payload.phone.strip(),
                "job_role": payload.job_role.strip(),
                "job_description": payload.job_description.strip(),
                "maximum_score": payload.maximum_score.strip(),
                "enhancement_submitted_at": payload.enhanced_resume_uploaded_at.strip(),
                "mail_status": payload.mail_status.strip() or "not sent",
                "whatsapp_status": payload.whatsapp_status.strip() or "not sent",
                "call_by": payload.call_by.strip(),
                "payment_status": payload.payment_status.strip() or "not received",
                "plan": payload.plan.strip(),
                "amount_paid": payload.amount_paid.strip(),
                "resume_sent": payload.resume_sent,
                "call_status": payload.call_status.strip(),
                "remark": payload.remark.strip(),
            },
        )

        return CandidateDashboardRow(
            candidate_key=str(saved.get("candidate_key") or "").strip(),
            uid=str(saved.get("uid") or "").strip(),
            resume_id=str(saved.get("resume_id") or "").strip(),
            name=str(saved.get("name") or "").strip(),
            email=str(saved.get("email") or "").strip(),
            phone=str(saved.get("phone") or "").strip(),
            job_role=str(saved.get("job_role") or "").strip(),
            job_description=str(saved.get("job_description") or "").strip(),
            last_score=None,
            old_resume_name="",
            old_resume_candidate_id="",
            old_resume_submitted_at="",
            old_resume_submitted_date_display="",
            maximum_score=str(saved.get("maximum_score") or "").strip(),
            enhanced_resume_name=str(saved.get("enhanced_resume_name") or "").strip(),
            enhanced_resume_uploaded_at=str(saved.get("enhancement_submitted_at") or "").strip(),
            enhanced_resume_uploaded_date_display=_format_dashboard_date(str(saved.get("enhancement_submitted_at") or "").strip()),
            mail_status=str(saved.get("mail_status") or "not sent").strip() or "not sent",
            whatsapp_status=str(saved.get("whatsapp_status") or "not sent").strip() or "not sent",
            call_by=str(saved.get("call_by") or "").strip(),
            payment_status=str(saved.get("payment_status") or "not received").strip() or "not received",
            plan=str(saved.get("plan") or "").strip(),
            amount_paid=str(saved.get("amount_paid") or "").strip(),
            resume_sent=bool(saved.get("resume_sent") or False),
            call_status=str(saved.get("call_status") or "").strip(),
            remark=str(saved.get("remark") or "").strip(),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to save candidate dashboard data: {exc}") from exc


@app.delete(
    f"/api/{API_VERSION}/candidate-dashboard/{{candidate_key}}",
    responses={500: {"model": ErrorResponse}},
)
def delete_candidate_dashboard_v1(
    candidate_key: str,
    _auth_email: str = Depends(_require_dashboard_auth),
) -> dict[str, bool]:
    try:
        store = CandidateDashboardStore.from_env()
        if not store.is_configured():
            raise HTTPException(status_code=500, detail="Candidate dashboard storage is not configured")
        store.soft_delete_detail(candidate_key)
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to delete candidate dashboard data: {exc}") from exc


@app.post(
    f"/api/{API_VERSION}/candidate-dashboard/{{candidate_key}}/enhanced-resume",
    response_model=CandidateDashboardRow,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def upload_candidate_dashboard_resume_v1(
    candidate_key: str,
    resume_id: str = Form(default=""),
    improved_resume_file: UploadFile = File(...),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> CandidateDashboardRow:
    temp_path: Path | None = None
    suffix = _validate_extension(improved_resume_file)

    try:
        temp_path = await _write_upload_to_temp(improved_resume_file, suffix)
        store = CandidateDashboardStore.from_env()
        saved = store.upload_improved_resume(
            candidate_key=candidate_key,
            resume_id=resume_id.strip(),
            file_path=temp_path,
            original_filename=improved_resume_file.filename or f"resume{suffix}",
            content_type=improved_resume_file.content_type,
        )
        return CandidateDashboardRow(
            candidate_key=str(saved.get("candidate_key") or "").strip(),
            uid=str(saved.get("uid") or "").strip(),
            resume_id=str(saved.get("resume_id") or "").strip(),
            name=str(saved.get("name") or "").strip(),
            email=str(saved.get("email") or "").strip(),
            phone=str(saved.get("phone") or "").strip(),
            job_role=str(saved.get("job_role") or "").strip(),
            job_description=str(saved.get("job_description") or "").strip(),
            last_score=None,
            old_resume_name="",
            old_resume_candidate_id="",
            old_resume_submitted_at="",
            old_resume_submitted_date_display="",
            maximum_score=str(saved.get("maximum_score") or "").strip(),
            enhanced_resume_name=str(saved.get("enhanced_resume_name") or "").strip(),
            enhanced_resume_uploaded_at=str(saved.get("enhancement_submitted_at") or "").strip(),
            enhanced_resume_uploaded_date_display=_format_dashboard_date(str(saved.get("enhancement_submitted_at") or "").strip()),
            mail_status=str(saved.get("mail_status") or "not sent").strip() or "not sent",
            whatsapp_status=str(saved.get("whatsapp_status") or "not sent").strip() or "not sent",
            call_by=str(saved.get("call_by") or "").strip(),
            payment_status=str(saved.get("payment_status") or "not received").strip() or "not received",
            plan=str(saved.get("plan") or "").strip(),
            amount_paid=str(saved.get("amount_paid") or "").strip(),
            resume_sent=bool(saved.get("resume_sent") or False),
            call_status=str(saved.get("call_status") or "").strip(),
            remark=str(saved.get("remark") or "").strip(),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to upload improved resume: {exc}") from exc
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)


@app.get(
    f"/api/{API_VERSION}/candidate-dashboard/{{candidate_key}}/enhanced-resume",
    responses={404: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
def download_candidate_dashboard_resume_v1(
    candidate_key: str,
    _auth_email: str = Depends(_require_dashboard_auth),
) -> Response:
    try:
        store = CandidateDashboardStore.from_env()
        download = store.download_improved_resume(candidate_key)
        if download is None:
            raise HTTPException(status_code=404, detail=f"Improved resume not found for candidate_key={candidate_key}")
        return _download_response(download.filename, download.content_type, download.body)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to download improved resume: {exc}") from exc


@app.post(
    f"/api/{API_VERSION}/analyze/ats",
    response_model=AtsAnalyzeResponse,
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def analyze_ats_v1(
    resume_file: UploadFile = File(...),
    jd_text: str = Form(default=""),
    job_description: str = Form(default=""),
    jd_texts: list[str] = Form(default=[]),
    use_repo_jd_library: bool = Form(default=False),
    target_role: str = Form(default=""),
    job_role: str = Form(default=""),
    benchmark_role: str = Form(default=""),
    firebase_user_uid: str = Form(default=""),
    firebase_user_name: str = Form(default=""),
    firebase_user_email: str = Form(default=""),
) -> AtsAnalyzeResponse:
    request_started = time.perf_counter()
    temp_path: Path | None = None
    suffix = _validate_extension(resume_file)

    parser = ResumeParser()

    try:
        effective_job_description = job_description.strip() or jd_text.strip()
        effective_job_role = job_role.strip() or target_role.strip()
        effective_benchmark_role = benchmark_role.strip()
        temp_path = await _write_upload_to_temp(resume_file, suffix)
        file_size = temp_path.stat().st_size if temp_path.exists() else 0
        raw_max_mb = str(os.getenv("ATS_MAX_UPLOAD_MB", str(DEFAULT_ATS_MAX_UPLOAD_MB))).strip()
        max_upload_mb = int(raw_max_mb) if raw_max_mb.isdigit() and int(raw_max_mb) > 0 else DEFAULT_ATS_MAX_UPLOAD_MB
        max_upload_bytes = max_upload_mb * 1024 * 1024
        if file_size > max_upload_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"Uploaded file is too large ({round(file_size / (1024 * 1024), 2)} MB). Max allowed: {max_upload_mb} MB.",
            )

        jd_data = _build_scoring_jd_context(
            effective_job_description,
            jd_texts,
            use_repo_jd_library=use_repo_jd_library,
        )
        jd_data = _backfill_sparse_jd_for_scoring(
            jd_data,
            fallback_text=effective_job_description,
        )
        if jd_data is not None and _should_treat_custom_jd_as_role_hint(
            effective_job_description,
            jd_data,
        ):
            resolved_role_hint = _resolve_role_profile_key(effective_job_description)
            if resolved_role_hint:
                effective_benchmark_role = effective_benchmark_role or resolved_role_hint
                if not effective_job_role or effective_job_role.strip().lower() == "other":
                    effective_job_role = format_role_profile_label(resolved_role_hint)
                jd_data = None
        has_jd = jd_data is not None
        logger.info(
            "ATS analyze started filename=%s size_bytes=%d mode=%s",
            resume_file.filename or "resume",
            file_size,
            "jd" if has_jd else "resume_only",
        )

        if has_jd:
            _validate_jd_for_scoring(jd_data)

        parse_started = time.perf_counter()
        parsed = parser.parse_file(
            temp_path,
            jd_context=jd_data,
            enable_section_llm=PARSER_SECTION_LLM_ENABLED,
        )
        logger.info("ATS analyze parse completed in %.2fs", time.perf_counter() - parse_started)

        resume_dict = parsed.to_dict()
        resume_parse_diagnostics = _build_resume_parse_diagnostics(resume_dict)
        resume_entities = resume_dict.get("entities", {})
        resume_metadata = resume_dict.get("metadata", {})
        resume_sections = resume_dict.get("sections", {})
        resume_text = str(resume_dict.get("raw_text", "") or "")
        resume_experience = _coerce_list(resume_entities.get("experience"))
        resume_skills = resume_entities.get("skills", {})
        resume_bullets = flatten_experience_bullets(resume_experience)

        scoring_started = time.perf_counter()
        if has_jd:
            jd_payload = cast(dict[str, Any], jd_data or {})
            jd_skills_required = _coerce_list(jd_payload.get("skills_required"))
            jd_skills_optional = _coerce_list(jd_payload.get("skills_optional"))
            jd_skills = sorted(set(jd_skills_required) | set(jd_skills_optional))
            jd_responsibilities = _coerce_list(jd_payload.get("responsibilities"))

            skill_alignment = align_skills(
                resume_skills=resume_skills,
                jd_skills=jd_skills,
                experience_bullets=resume_bullets,
                has_project_section=any("project" in str(k).lower() for k in resume_sections.keys()),
            )
            experience_alignment = align_experience(
                jd_responsibilities=jd_responsibilities,
                jd_importance=jd_payload.get("importance_weights", {}),
                resume_experience=resume_experience,
                resume_bullets=resume_bullets,
            )
            ats_analysis = compute_ats_score(
                skill_alignment=skill_alignment,
                experience_alignment=experience_alignment,
                resume_entities=resume_entities,
                resume_metadata=resume_metadata,
                jd_context=jd_payload,
                resume_sections=resume_sections,
                resume_text=resume_text,
            )
            if not effective_benchmark_role:
                ats_analysis = normalized_visible_component_score_result(ats_analysis)
            mode: AnalyzeMode = "jd"
        else:
            ats_analysis = compute_resume_only_score(
                resume_entities=resume_entities,
                resume_metadata=resume_metadata,
                resume_text=resume_text,
                benchmark_role=effective_benchmark_role or effective_job_role or None,
            )
            mode = "resume_only"

        logger.info("ATS analyze scoring completed in %.2fs", time.perf_counter() - scoring_started)
        logger.info("ATS analyze finished in %.2fs", time.perf_counter() - request_started)

        decision, confidence, reasons, fail_reasons = _decision_payload(ats_analysis)
        score, percentile = _score_payload(ats_analysis)
        parsed_candidate_name, parsed_candidate_email, parsed_phone_number = _parse_resume_contact_fields(resume_entities)
        stored_submission = _try_persist_ats_submission(
            file_path=temp_path,
            original_filename=resume_file.filename or f"resume{suffix}",
            content_type=resume_file.content_type,
            target_role=effective_job_role,
            jd_text=effective_job_description,
            score=score,
            parsed_candidate_name=parsed_candidate_name,
            parsed_candidate_email=parsed_candidate_email,
            parsed_phone_number=parsed_phone_number,
            firebase_user_uid=firebase_user_uid,
            firebase_user_name=firebase_user_name,
            firebase_user_email=firebase_user_email,
        )
        if stored_submission is None:
            raise HTTPException(status_code=500, detail="ATS submission storage is not configured")

        return AtsAnalyzeResponse(
            ok=True,
            mode=mode,
            target_role=effective_job_role,
            decision=decision,
            confidence=confidence,
            score=score,
            percentile=percentile,
            reasons=reasons,
            fail_reasons=fail_reasons,
            ats_score=score,
            components=_coerce_dict(ats_analysis.get("components", {})),
            breakdown=_build_breakdown_items(ats_analysis),
            issues=_derive_issues_from_ats(ats_analysis),
            raw=ats_analysis,
            resume_parse=resume_parse_diagnostics,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("ATS analyze failed after %.2fs", time.perf_counter() - request_started)
        raise HTTPException(status_code=500, detail=f"Failed to analyze resume: {exc}") from exc
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)


@app.post(
    f"/api/{API_VERSION}/analyze/ats/fix",
    response_model=AtsFixResponse,
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def fix_ats_with_ai_v1(
    resume_file: UploadFile = File(...),
    jd_text: str = Form(default=""),
    jd_texts: list[str] = Form(default=[]),
    use_repo_jd_library: bool = Form(default=False),
    target_role: str = Form(default=""),
    rewrite_mode: str = Form(default="ats_rewrite"),
) -> AtsFixResponse:
    temp_path: Path | None = None
    suffix = _validate_extension(resume_file)
    parser = ResumeParser()

    try:
        jd_data = _build_scoring_jd_context(
            jd_text,
            jd_texts,
            use_repo_jd_library=use_repo_jd_library,
        )
        if jd_data is not None:
            _validate_jd_for_scoring(jd_data)

        temp_path = await _write_upload_to_temp(resume_file, suffix)
        parsed = parser.parse_file(
            temp_path,
            jd_context=jd_data,
            enable_section_llm=PARSER_SECTION_LLM_ENABLED,
        )
        resume_dict = parsed.to_dict()

        # Use the same canonical parse output for generation and scoring.
        generation_resume_dict = resume_dict
        resume_parse_diagnostics = _build_resume_parse_diagnostics(generation_resume_dict)

        before_text = str(resume_dict.get("raw_text", "") or "")
        resume_entities = _coerce_dict(resume_dict.get("entities", {}))
        resume_metadata = _coerce_dict(resume_dict.get("metadata", {}))
        resume_sections = _coerce_dict(resume_dict.get("sections", {}))
        resume_experience = _coerce_list(resume_entities.get("experience"))
        resume_skills = resume_entities.get("skills", {})
        resume_bullets = flatten_experience_bullets(resume_experience)

        if jd_data is not None:
            jd_skills_required = _coerce_list(jd_data.get("skills_required"))
            jd_skills_optional = _coerce_list(jd_data.get("skills_optional"))
            jd_skills = sorted(set(jd_skills_required) | set(jd_skills_optional))
            jd_responsibilities = _coerce_list(jd_data.get("responsibilities"))

            skill_alignment = align_skills(
                resume_skills=resume_skills,
                jd_skills=jd_skills,
                experience_bullets=resume_bullets,
                has_project_section=any("project" in str(k).lower() for k in resume_sections.keys()),
            )
            experience_alignment = align_experience(
                jd_responsibilities=jd_responsibilities,
                jd_importance=jd_data.get("importance_weights", {}),
                resume_experience=resume_experience,
                resume_bullets=resume_bullets,
            )
            before_analysis = compute_ats_score(
                skill_alignment=skill_alignment,
                experience_alignment=experience_alignment,
                resume_entities=resume_entities,
                resume_metadata=resume_metadata,
                jd_context=jd_data,
                resume_sections=resume_sections,
                resume_text=before_text,
            )
            mode: AnalyzeMode = "jd"
        else:
            before_analysis = compute_resume_only_score(
                resume_entities=resume_entities,
                resume_metadata=resume_metadata,
                resume_text=before_text,
            )
            mode = "resume_only"

        normalized_rewrite_mode = _normalize_rewrite_mode(rewrite_mode)

        generation_input = _resume_data_to_generation_input(
            resume_data=generation_resume_dict,
            fallback_name=Path(resume_file.filename or "resume").stem,
        )
        generation_input["rewrite_mode"] = normalized_rewrite_mode
        if target_role.strip():
            generation_input["target_role"] = target_role.strip()
        if isinstance(jd_data, dict) and jd_data:
            jd_generation_context = dict(jd_data)
            jd_generation_context.update(enrich_jd_context(jd_data))
            generation_input["jd_context"] = jd_generation_context
        elif mode == "resume_only" and isinstance(before_analysis, dict):
            # Build synthetic JD context from the inferred role's benchmark profile
            # so the LLM knows which skills/responsibilities to optimize for.
            benchmark_profile = _coerce_dict(before_analysis.get("benchmark_profile", {}))
            inferred_role = str(before_analysis.get("inferred_role", "")).strip()
            if benchmark_profile:
                synthetic_jd_context: dict[str, Any] = {
                    "job_title": inferred_role,
                    "skills_required": list(benchmark_profile.get("skills", [])),
                    "responsibilities": list(benchmark_profile.get("responsibilities", [])),
                }
                synthetic_jd_context.update(enrich_jd_context(synthetic_jd_context))
                generation_input["jd_context"] = synthetic_jd_context
                jd_data = synthetic_jd_context
                if not str(generation_input.get("target_role", "")).strip() and inferred_role:
                    generation_input["target_role"] = inferred_role

        llm_engine = LLMAnalysisEngine(api_key=None)
        generated = llm_engine.generate_resume(user_input=generation_input, jd_data=jd_data)
        optimized_text = str(generated.get("resume_text", "") or "").strip()
        latex_source = str(generated.get("latex_source", "") or "")
        if not optimized_text:
            raise HTTPException(status_code=500, detail="LLM returned empty optimized resume")

        # Re-parse optimized text so ATS recomputation is aligned with what users download.
        optimized_parse = parser.parse_text(
            optimized_text,
            jd_context=jd_data,
        )
        optimized_resume_dict = optimized_parse.to_dict()
        optimized_resume_entities = _coerce_dict(optimized_resume_dict.get("entities", {}))
        optimized_resume_metadata = _coerce_dict(optimized_resume_dict.get("metadata", {}))
        optimized_resume_sections = _coerce_dict(optimized_resume_dict.get("sections", {}))
        optimized_resume_experience = _coerce_list(optimized_resume_entities.get("experience"))
        optimized_resume_skills = optimized_resume_entities.get("skills", {})
        optimized_resume_bullets = flatten_experience_bullets(optimized_resume_experience)

        if mode == "jd":
            jd_payload = cast(dict[str, Any], jd_data or {})
            jd_skills_required = _coerce_list(jd_payload.get("skills_required"))
            jd_skills_optional = _coerce_list(jd_payload.get("skills_optional"))
            jd_skills = sorted(set(jd_skills_required) | set(jd_skills_optional))
            jd_responsibilities = _coerce_list(jd_payload.get("responsibilities"))

            optimized_skill_alignment = align_skills(
                resume_skills=optimized_resume_skills,
                jd_skills=jd_skills,
                experience_bullets=optimized_resume_bullets,
                has_project_section=any("project" in str(k).lower() for k in optimized_resume_sections.keys()),
            )
            optimized_experience_alignment = align_experience(
                jd_responsibilities=jd_responsibilities,
                jd_importance=jd_payload.get("importance_weights", {}),
                resume_experience=optimized_resume_experience,
                resume_bullets=optimized_resume_bullets,
            )
            after_analysis = compute_ats_score(
                skill_alignment=optimized_skill_alignment,
                experience_alignment=optimized_experience_alignment,
                resume_entities=optimized_resume_entities,
                resume_metadata=optimized_resume_metadata,
                jd_context=jd_payload,
                resume_sections=optimized_resume_sections,
                resume_text=optimized_text,
            )
        else:
            after_analysis = compute_resume_only_score(
                resume_entities=optimized_resume_entities,
                resume_metadata=optimized_resume_metadata,
                resume_text=optimized_text,
            )

        before_score, _before_percentile = _score_payload(before_analysis)
        after_score, _after_percentile = _score_payload(after_analysis)
        non_regression_applied = False
        if after_score < before_score:
            logger.warning(
                "ATS fix regression detected (%s -> %s). Returning baseline content to enforce non-regression.",
                before_score,
                after_score,
            )
            optimized_text = before_text
            after_analysis = before_analysis
            non_regression_applied = True

        candidate_name = str(generation_input.get("name", "Candidate")).strip() or "Candidate"
        pdf_base64 = str(generated.get("pdf_base64", "") or "")
        docx_base64 = str(generated.get("docx_base64", "") or "")
        if not pdf_base64:
            raise HTTPException(status_code=500, detail="LLM did not return PDF output")
        if not docx_base64:
            raise HTTPException(status_code=500, detail="LLM did not return DOCX output")
        pdf_bytes = base64.b64decode(pdf_base64)
        txt_bytes = optimized_text.encode("utf-8")
        base_name = candidate_name.replace(" ", "_") or "resume"

        files = [
            GeneratedFileItem(
                format="txt",
                filename=f"{base_name}_optimized_resume.txt",
                mime_type="text/plain",
                base64_data=base64.b64encode(txt_bytes).decode("utf-8"),
            ),
            GeneratedFileItem(
                format="pdf",
                filename=f"{base_name}_optimized_resume.pdf",
                mime_type="application/pdf",
                base64_data=pdf_base64,
            ),
            GeneratedFileItem(
                format="docx",
                filename=f"{base_name}_optimized_resume.docx",
                mime_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                base64_data=docx_base64,
            ),
        ]

        before_score, _before_percentile = _score_payload(before_analysis)
        after_score, _after_percentile = _score_payload(after_analysis)
        before_decision, before_confidence, _before_reasons, _before_fail = _decision_payload(before_analysis)
        after_decision, after_confidence, _after_reasons, _after_fail = _decision_payload(after_analysis)

        notes = [
            "Optimized resume generated with structured data and LaTeX rendering.",
            "Downloads include TXT, PDF, and DOCX formats.",
            f"Rewrite mode applied: {normalized_rewrite_mode}.",
        ]
        if non_regression_applied:
            notes.append("Optimization was reverted to baseline content to prevent ATS score regression.")

        return AtsFixResponse(
            ok=True,
            mode=mode,
            rewrite_mode=normalized_rewrite_mode,
            target_role=target_role.strip(),
            before_decision=before_decision,
            after_decision=after_decision,
            before_confidence=before_confidence,
            after_confidence=after_confidence,
            before_score=before_score,
            after_score=after_score,
            before_text=before_text,
            optimized_text=optimized_text,
            latex_source=latex_source,
            files=files,
            notes=notes,
            resume_parse=resume_parse_diagnostics,
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to optimize resume with AI: {exc}") from exc
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)


@app.post(
    f"/api/{API_VERSION}/analyze/full",
    response_model=FullAnalysisResponse,
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def analyze_full_v1(
    resume_file: UploadFile = File(...),
    jd_text: str = Form(...),
    include_llm_recommendations: bool = Form(default=True),
) -> FullAnalysisResponse:
    if len(jd_text.strip()) < 20:
        raise HTTPException(status_code=400, detail="jd_text must be at least 20 characters")

    resume_suffix = _validate_extension(resume_file)
    temp_resume_path: Path | None = None
    temp_jd_path: Path | None = None

    try:
        temp_resume_path = await _write_upload_to_temp(resume_file, resume_suffix)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="w", encoding="utf-8") as jd_file:
            jd_file.write(jd_text)
            temp_jd_path = Path(jd_file.name)

        service = ResumeAnalysisService()
        result = service.analyze_resume_against_jd(
            resume_path=str(temp_resume_path),
            jd_path=str(temp_jd_path),
            include_llm_recommendations=include_llm_recommendations,
        )
        return FullAnalysisResponse(ok=True, result=result)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed full analysis: {exc}") from exc
    finally:
        if temp_resume_path and temp_resume_path.exists():
            temp_resume_path.unlink(missing_ok=True)
        if temp_jd_path and temp_jd_path.exists():
            temp_jd_path.unlink(missing_ok=True)


# Backward-compatible aliases for existing frontend calls.
@app.get("/api/health", response_model=HealthResponse)
def health_legacy() -> HealthResponse:
    return health_v1()


@app.post("/api/analytics/engagement", response_model=EngagementEventResponse, status_code=202)
def track_engagement_legacy(payload: EngagementEventRequest) -> EngagementEventResponse:
    return track_engagement_v1(payload)


@app.get("/api/candidates", response_model=CandidateSubmissionsResponse)
def improve_submissions_legacy(
    limit: int = Query(default=200, ge=1, le=1000),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> CandidateSubmissionsResponse:
    return improve_submissions_v1(limit=limit, _auth_email=_auth_email)


@app.get("/api/resume/download")
def improve_download_legacy(
    candidate_id: str = Query(..., min_length=1),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> Response:
    return improve_download_v1(candidate_id=candidate_id, _auth_email=_auth_email)


@app.post("/api/ats/analyze", response_model=AtsAnalyzeResponse)
async def analyze_ats_legacy(
    resume_file: UploadFile = File(...),
    jd_text: str = Form(default=""),
    job_description: str = Form(default=""),
    jd_texts: list[str] = Form(default=[]),
    use_repo_jd_library: bool = Form(default=False),
    target_role: str = Form(default=""),
    job_role: str = Form(default=""),
    benchmark_role: str = Form(default=""),
    firebase_user_uid: str = Form(default=""),
    firebase_user_name: str = Form(default=""),
    firebase_user_email: str = Form(default=""),
) -> AtsAnalyzeResponse:
    return await analyze_ats_v1(
        resume_file=resume_file,
        jd_text=jd_text,
        job_description=job_description,
        jd_texts=jd_texts,
        use_repo_jd_library=use_repo_jd_library,
        target_role=target_role,
        job_role=job_role,
        benchmark_role=benchmark_role,
        firebase_user_uid=firebase_user_uid,
        firebase_user_name=firebase_user_name,
        firebase_user_email=firebase_user_email,
    )


@app.get("/api/ats/submissions", response_model=AtsStoredSubmissionsResponse)
def ats_submissions_legacy(
    limit: int = Query(default=200, ge=1, le=1000),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> AtsStoredSubmissionsResponse:
    return ats_submissions_v1(limit=limit, _auth_email=_auth_email)


@app.get("/api/ats/download")
def ats_download_legacy(
    submission_id: str = Query(..., min_length=1),
    _auth_email: str = Depends(_require_dashboard_auth),
) -> Response:
    return ats_download_v1(submission_id=submission_id, _auth_email=_auth_email)


@app.post("/api/improve/submit", response_model=ImproveSubmitResponse)
async def improve_submit_legacy(
    candidate_name: str = Form(...),
    candidate_email_address: str = Form(...),
    phone_number: str = Form(default=""),
    job_role: str = Form(default=""),
    linkedin_profile_link: str = Form(default=""),
    candidate_uid: str = Form(default=""),
    company_slug: str = Form(default=""),
    aadhar_card_number: str = Form(default=""),
    pan_card_number: str = Form(default=""),
    passport_number: str = Form(default=""),
    resume_file: UploadFile = File(...),
    aadhar_card_file: UploadFile | None = File(default=None),
    pan_card_file: UploadFile | None = File(default=None),
    tenth_marksheet_file: UploadFile | None = File(default=None),
    twelfth_marksheet_file: UploadFile | None = File(default=None),
    university_marksheet_file: UploadFile | None = File(default=None),
) -> ImproveSubmitResponse:
    return await improve_submit_v1(
        candidate_name=candidate_name,
        candidate_email_address=candidate_email_address,
        phone_number=phone_number,
        job_role=job_role,
        linkedin_profile_link=linkedin_profile_link,
        candidate_uid=candidate_uid,
        company_slug=company_slug,
        aadhar_card_number=aadhar_card_number,
        pan_card_number=pan_card_number,
        passport_number=passport_number,
        resume_file=resume_file,
        aadhar_card_file=aadhar_card_file,
        pan_card_file=pan_card_file,
        tenth_marksheet_file=tenth_marksheet_file,
        twelfth_marksheet_file=twelfth_marksheet_file,
        university_marksheet_file=university_marksheet_file,
    )
