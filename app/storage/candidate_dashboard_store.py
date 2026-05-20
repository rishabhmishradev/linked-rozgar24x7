"""Persist candidate dashboard details and improved resumes."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import importlib
import mimetypes
import os
from pathlib import Path
import re
from typing import Any
from urllib.parse import parse_qs, quote, urlparse
from zoneinfo import ZoneInfo


_DEFAULT_AWS_REGION = "ap-south-1"
_DEFAULT_DDB_TABLE = "candidate-dashboard-details"
_DEFAULT_S3_BUCKET = "improved-resumes"
_DEFAULT_S3_FOLDER_TIMEZONE = ZoneInfo("Asia/Kolkata")
_FILENAME_SANITIZE_RE = re.compile(r"[^A-Za-z0-9._-]+")
_DEFAULT_RECORD_STATUS = "not deleted"
_DELETED_RECORD_STATUS = "deleted"


@dataclass(frozen=True)
class DownloadedImprovedResume:
    filename: str
    content_type: str
    body: bytes


def _sanitize_filename(filename: str) -> str:
    cleaned = _FILENAME_SANITIZE_RE.sub("_", Path(filename).name).strip("._")
    return cleaned or "resume"


def _guess_content_type(filename: str, fallback: str | None) -> str:
    if fallback and fallback.strip():
        return fallback.strip()
    guessed, _ = mimetypes.guess_type(filename)
    return guessed or "application/octet-stream"


def _build_console_resume_link(bucket_name: str, object_key: str, aws_region: str | None) -> str:
    safe_region = (aws_region or _DEFAULT_AWS_REGION).strip() or _DEFAULT_AWS_REGION
    encoded_key = quote(object_key, safe="")
    return (
        f"https://s3.console.aws.amazon.com/s3/object/{bucket_name}"
        f"?region={safe_region}&bucketType=general&prefix={encoded_key}"
    )


def _s3_folder_date(timestamp: datetime) -> str:
    return timestamp.astimezone(_DEFAULT_S3_FOLDER_TIMEZONE).strftime("%Y-%m-%d")


def _parse_s3_uri(value: str) -> tuple[str, str] | None:
    cleaned = value.strip()
    if not cleaned.startswith("s3://"):
        return None

    without_scheme = cleaned[5:]
    if "/" not in without_scheme:
        return None

    bucket_name, object_key = without_scheme.split("/", 1)
    bucket_name = bucket_name.strip()
    object_key = object_key.strip()
    if not bucket_name or not object_key:
        return None

    return bucket_name, object_key


def _extract_console_link_parts(value: str) -> tuple[str, str] | None:
    cleaned = value.strip()
    if not cleaned.startswith("https://s3.console.aws.amazon.com/s3/object/"):
        return None

    parsed = urlparse(cleaned)
    path = parsed.path.strip("/")
    parts = path.split("/")
    if len(parts) < 3:
        return None

    bucket_name = parts[2].strip()
    prefix_values = parse_qs(parsed.query).get("prefix", [])
    object_key = prefix_values[0].strip() if prefix_values else ""
    if not bucket_name or not object_key:
        return None

    return bucket_name, object_key


def _resolve_storage_location(item: dict[str, Any], default_bucket_name: str | None = None) -> tuple[str, str] | None:
    bucket_name = str(
        item.get("enhanced_resume_bucket_name")
        or item.get("bucket_name")
        or default_bucket_name
        or ""
    ).strip()
    object_key = str(
        item.get("enhanced_resume_object_key")
        or item.get("object_key")
        or item.get("s3_key")
        or ""
    ).strip()
    if bucket_name and object_key:
        return bucket_name, object_key

    resume_link_value = str(
        item.get("enhanced_resume_link")
        or item.get("resume_link")
        or ""
    ).strip()
    s3_parts = _parse_s3_uri(resume_link_value)
    console_parts = _extract_console_link_parts(resume_link_value)
    parsed_parts = s3_parts or console_parts
    if not parsed_parts:
        return None

    parsed_bucket_name, parsed_object_key = parsed_parts
    return bucket_name or parsed_bucket_name, parsed_object_key


def normalize_dashboard_item(
    item: dict[str, Any],
    *,
    aws_region: str | None = None,
    default_bucket_name: str | None = None,
) -> dict[str, Any]:
    candidate_key = str(item.get("candidate_key") or "").strip()
    if not candidate_key:
        raise ValueError("candidate_key is required to normalize candidate dashboard items")

    normalized = {
        "candidate_key": candidate_key,
        "resume_id": str(item.get("resume_id") or "").strip(),
        "uid": str(item.get("uid") or "").strip(),
        "name": str(item.get("name") or "").strip(),
        "email": str(item.get("email") or "").strip(),
        "phone": str(item.get("phone") or "").strip(),
        "job_role": str(item.get("job_role") or "").strip(),
        "job_description": str(item.get("job_description") or "").strip(),
        "maximum_score": str(item.get("maximum_score") or "").strip(),
        "mail_status": str(item.get("mail_status") or "not sent").strip() or "not sent",
        "whatsapp_status": str(item.get("whatsapp_status") or "not sent").strip() or "not sent",
        "call_by": str(item.get("call_by") or "").strip(),
        "payment_status": str(item.get("payment_status") or "not received").strip() or "not received",
        "plan": str(item.get("plan") or "").strip(),
        "amount_paid": str(item.get("amount_paid") or "").strip(),
        "resume_sent": bool(item.get("resume_sent") or False),
        "status": str(item.get("status") or _DEFAULT_RECORD_STATUS).strip() or _DEFAULT_RECORD_STATUS,
        "call_status": str(item.get("call_status") or "").strip(),
        "remark": str(item.get("remark") or "").strip(),
        "enhancement_submitted_at": str(item.get("enhancement_submitted_at") or "").strip(),
        "enhanced_resume_uploaded_at": str(item.get("enhanced_resume_uploaded_at") or "").strip(),
        "created_at": str(item.get("created_at") or "").strip(),
        "updated_at": str(item.get("updated_at") or "").strip(),
    }

    storage = _resolve_storage_location(item, default_bucket_name=default_bucket_name)
    bucket_name = storage[0] if storage else str(default_bucket_name or "").strip()
    object_key = storage[1] if storage else ""

    if bucket_name and object_key:
        normalized["enhanced_resume_bucket_name"] = bucket_name
        normalized["enhanced_resume_object_key"] = object_key
        normalized["enhanced_resume_link"] = _build_console_resume_link(bucket_name, object_key, aws_region)
        normalized["enhanced_resume_name"] = str(item.get("enhanced_resume_name") or Path(object_key).name).strip()
    else:
        normalized["enhanced_resume_bucket_name"] = bucket_name
        normalized["enhanced_resume_object_key"] = object_key
        normalized["enhanced_resume_link"] = str(item.get("enhanced_resume_link") or "").strip()
        normalized["enhanced_resume_name"] = str(item.get("enhanced_resume_name") or "").strip()

    return normalized


class CandidateDashboardStore:
    """Stores editable dashboard fields and improved resumes."""

    def __init__(
        self,
        *,
        bucket_name: str | None,
        table_name: str | None,
        aws_region: str | None = None,
    ) -> None:
        self.bucket_name = (bucket_name or "").strip()
        self.table_name = (table_name or "").strip()
        self.aws_region = (aws_region or "").strip() or None

    @classmethod
    def from_env(cls) -> "CandidateDashboardStore":
        return cls(
            bucket_name=os.getenv("DASHBOARD_IMPROVED_RESUMES_S3_BUCKET", _DEFAULT_S3_BUCKET),
            table_name=os.getenv("DASHBOARD_DETAILS_DDB_TABLE", _DEFAULT_DDB_TABLE),
            aws_region=os.getenv("AWS_REGION", _DEFAULT_AWS_REGION),
        )

    def is_configured(self) -> bool:
        return bool(self.table_name)

    def list_details(self, *, limit: int = 500, include_deleted: bool = False) -> list[dict[str, Any]]:
        if not self.is_configured():
            return []

        table = self._create_dynamodb_resource().Table(self.table_name)
        items = self._scan_table_items(table, limit=limit)
        normalized = [
            normalize_dashboard_item(
                dict(item),
                aws_region=self.aws_region,
                default_bucket_name=self.bucket_name,
            )
            for item in items
        ]
        if not include_deleted:
            normalized = [
                row for row in normalized
                if str(row.get("status") or _DEFAULT_RECORD_STATUS).strip().lower() != _DELETED_RECORD_STATUS
            ]
        normalized.sort(key=lambda row: str(row.get("updated_at") or row.get("created_at") or ""), reverse=True)
        return normalized

    def get_detail(self, candidate_key: str) -> dict[str, Any] | None:
        if not self.is_configured():
            return None

        cleaned_candidate_key = str(candidate_key or "").strip()
        if not cleaned_candidate_key:
            return None

        table = self._create_dynamodb_resource().Table(self.table_name)
        response = table.get_item(Key={"candidate_key": cleaned_candidate_key})
        item = response.get("Item")
        if not item:
            return None

        return normalize_dashboard_item(
            dict(item),
            aws_region=self.aws_region,
            default_bucket_name=self.bucket_name,
        )

    def save_detail(self, candidate_key: str, values: dict[str, Any]) -> dict[str, Any]:
        if not self.is_configured():
            raise RuntimeError("Candidate dashboard storage is not configured")

        cleaned_candidate_key = str(candidate_key or "").strip()
        if not cleaned_candidate_key:
            raise ValueError("candidate_key is required")

        now = datetime.now(timezone.utc).isoformat()
        existing = self.get_detail(cleaned_candidate_key) or {}
        merged = {
            **existing,
            **{k: v for k, v in values.items() if v is not None},
            "candidate_key": cleaned_candidate_key,
            "created_at": str(existing.get("created_at") or now),
            "updated_at": now,
        }
        normalized = normalize_dashboard_item(
            merged,
            aws_region=self.aws_region,
            default_bucket_name=self.bucket_name,
        )
        table = self._create_dynamodb_resource().Table(self.table_name)
        table.put_item(Item=normalized)
        return normalized

    def soft_delete_detail(self, candidate_key: str) -> dict[str, Any]:
        existing = self.get_detail(candidate_key) or {}
        return self.save_detail(
            candidate_key,
            {
                **existing,
                "status": _DELETED_RECORD_STATUS,
            },
        )

    def upload_improved_resume(
        self,
        *,
        candidate_key: str,
        resume_id: str,
        file_path: Path,
        original_filename: str,
        content_type: str | None,
    ) -> dict[str, Any]:
        if not self.is_configured() or not self.bucket_name:
            raise RuntimeError("Candidate dashboard improved resume storage is not configured")

        timestamp = datetime.now(timezone.utc)
        safe_filename = _sanitize_filename(original_filename)
        object_key = f"{_s3_folder_date(timestamp)}/{resume_id.strip() or candidate_key.strip()}-{safe_filename}"
        resolved_content_type = _guess_content_type(safe_filename, content_type)

        s3_client = self._create_s3_client()
        with file_path.open("rb") as file_stream:
            s3_client.upload_fileobj(
                file_stream,
                self.bucket_name,
                object_key,
                ExtraArgs={
                    "ContentType": resolved_content_type,
                    "ServerSideEncryption": "AES256",
                },
            )

        return self.save_detail(
            candidate_key,
            {
                "resume_id": resume_id.strip(),
                "enhanced_resume_name": safe_filename,
                "enhanced_resume_bucket_name": self.bucket_name,
                "enhanced_resume_object_key": object_key,
                "enhanced_resume_link": _build_console_resume_link(self.bucket_name, object_key, self.aws_region),
                "enhanced_resume_uploaded_at": timestamp.isoformat(),
            },
        )

    def download_improved_resume(self, candidate_key: str) -> DownloadedImprovedResume | None:
        record = self.get_detail(candidate_key)
        if record is None:
            return None

        object_key = str(record.get("enhanced_resume_object_key") or "").strip()
        bucket_name = str(record.get("enhanced_resume_bucket_name") or self.bucket_name).strip()
        if not bucket_name or not object_key:
            return None

        s3_client = self._create_s3_client()
        response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
        filename = str(record.get("enhanced_resume_name") or Path(object_key).name or f"{candidate_key}.pdf")
        content_type = str(response.get("ContentType") or _guess_content_type(filename, None))
        body = response["Body"].read()
        return DownloadedImprovedResume(filename=filename, content_type=content_type, body=body)

    def _create_s3_client(self) -> Any:
        boto3 = importlib.import_module("boto3")
        return boto3.client("s3", region_name=self.aws_region)

    def _create_dynamodb_resource(self) -> Any:
        boto3 = importlib.import_module("boto3")
        return boto3.resource("dynamodb", region_name=self.aws_region)

    @staticmethod
    def _scan_table_items(table: Any, *, limit: int) -> list[dict[str, Any]]:
        collected: list[dict[str, Any]] = []
        scan_kwargs: dict[str, Any] = {}
        remaining = max(1, limit)

        while remaining > 0:
            page = table.scan(Limit=remaining, **scan_kwargs)
            page_items = [dict(item) for item in page.get("Items", [])]
            collected.extend(page_items)
            remaining = limit - len(collected)
            last_evaluated_key = page.get("LastEvaluatedKey")
            if remaining <= 0 or not last_evaluated_key:
                break
            scan_kwargs["ExclusiveStartKey"] = last_evaluated_key

        return collected[:limit]
