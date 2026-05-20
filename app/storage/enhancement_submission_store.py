"""Persist resume enhancement submissions to S3 and DynamoDB."""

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
from uuid import uuid4
from zoneinfo import ZoneInfo


_DEFAULT_AWS_REGION = "ap-south-1"
_DEFAULT_DDB_TABLE = "resume_enhancement_details"
_DEFAULT_S3_BUCKET = "rozgar-enhancement-resume"
_DEFAULT_S3_PREFIX = "uploads/resume-enhancement"
_DEFAULT_S3_FOLDER_TIMEZONE = ZoneInfo("Asia/Kolkata")
_FILENAME_SANITIZE_RE = re.compile(r"[^A-Za-z0-9._-]+")


@dataclass(frozen=True)
class StoredEnhancementSubmission:
    candidate_id: str
    bucket_name: str
    object_key: str
    resume_link: str
    candidate_submitted_date: str


@dataclass(frozen=True)
class DownloadedEnhancementResume:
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
    bucket_name = str(item.get("bucket_name") or default_bucket_name or "").strip()
    object_key = str(item.get("object_key") or item.get("s3_key") or "").strip()
    if bucket_name and object_key:
        return bucket_name, object_key

    resume_link_value = str(item.get("candidate_resume_link") or item.get("resume_link") or "").strip()
    s3_parts = _parse_s3_uri(resume_link_value)
    console_parts = _extract_console_link_parts(resume_link_value)
    parsed_parts = s3_parts or console_parts
    if not parsed_parts:
        return None

    parsed_bucket_name, parsed_object_key = parsed_parts
    return bucket_name or parsed_bucket_name, parsed_object_key


def normalize_candidate_item(item: dict[str, Any], *, aws_region: str | None = None, default_bucket_name: str | None = None) -> dict[str, Any]:
    candidate_id = str(item.get("candidate_id") or "").strip()
    if not candidate_id:
        raise ValueError("candidate_id is required to normalize enhancement submission items")

    storage = _resolve_storage_location(item, default_bucket_name=default_bucket_name)
    bucket_name = storage[0] if storage else str(default_bucket_name or "").strip()
    object_key = storage[1] if storage else ""

    resume_link = str(item.get("candidate_resume_link") or item.get("resume_link") or "").strip()
    if bucket_name and object_key:
        resume_link = _build_console_resume_link(bucket_name, object_key, aws_region)

    normalized = {
        "candidate_id": candidate_id,
        "candidate_name": str(item.get("candidate_name") or "").strip(),
        "candidate_email_address": str(item.get("candidate_email_address") or "").strip(),
        "phone_number": str(item.get("phone_number") or "").strip(),
        "candidate_submitted_date": str(item.get("candidate_submitted_date") or "").strip(),
        "resume_link": resume_link,
        "bucket_name": bucket_name,
        "s3_key": object_key,
    }
    candidate_uid = str(item.get("candidate_uid") or "").strip()
    if candidate_uid:
        normalized["candidate_uid"] = candidate_uid
    return normalized


class EnhancementSubmissionStore:
    """Uploads improve-form resumes to S3 and stores candidate metadata in DynamoDB."""

    def __init__(
        self,
        *,
        bucket_name: str | None,
        table_name: str | None,
        s3_prefix: str = _DEFAULT_S3_PREFIX,
        aws_region: str | None = None,
    ) -> None:
        self.bucket_name = (bucket_name or "").strip()
        self.table_name = (table_name or "").strip()
        self.s3_prefix = (s3_prefix or _DEFAULT_S3_PREFIX).strip().strip("/")
        self.aws_region = (aws_region or "").strip() or None

    @classmethod
    def from_env(cls) -> "EnhancementSubmissionStore":
        return cls(
            bucket_name=os.getenv("ENHANCEMENT_UPLOADS_S3_BUCKET", _DEFAULT_S3_BUCKET),
            table_name=os.getenv("ENHANCEMENT_UPLOADS_DDB_TABLE", _DEFAULT_DDB_TABLE),
            s3_prefix=os.getenv("ENHANCEMENT_UPLOADS_S3_PREFIX", _DEFAULT_S3_PREFIX),
            aws_region=os.getenv("AWS_REGION", _DEFAULT_AWS_REGION),
        )

    def is_configured(self) -> bool:
        return bool(self.bucket_name and self.table_name)

    def list_submissions(self, *, limit: int = 200) -> list[dict[str, Any]]:
        if not self.is_configured():
            return []

        table = self._create_dynamodb_resource().Table(self.table_name)
        items = self._scan_table_items(table, limit=limit)
        normalized = [
            normalize_candidate_item(
                dict(item),
                aws_region=self.aws_region,
                default_bucket_name=self.bucket_name,
            )
            for item in items
        ]
        normalized.sort(key=lambda row: str(row.get("candidate_submitted_date") or ""), reverse=True)
        return normalized

    def get_submission(self, candidate_id: str) -> dict[str, Any] | None:
        if not self.is_configured():
            return None

        cleaned_candidate_id = str(candidate_id or "").strip()
        if not cleaned_candidate_id:
            return None

        table = self._create_dynamodb_resource().Table(self.table_name)
        response = table.get_item(Key={"candidate_id": cleaned_candidate_id})
        item = response.get("Item")
        if not item:
            return None

        return normalize_candidate_item(
            dict(item),
            aws_region=self.aws_region,
            default_bucket_name=self.bucket_name,
        )

    def download_submission(self, candidate_id: str) -> DownloadedEnhancementResume | None:
        record = self.get_submission(candidate_id)
        if record is None:
            return None

        s3_key = str(record.get("s3_key") or "").strip()
        bucket_name = str(record.get("bucket_name") or self.bucket_name).strip()
        if not bucket_name or not s3_key:
            return None

        s3_client = self._create_s3_client()
        response = s3_client.get_object(Bucket=bucket_name, Key=s3_key)
        filename = Path(s3_key).name or f"{candidate_id}.pdf"
        content_type = str(response.get("ContentType") or _guess_content_type(filename, None))
        body = response["Body"].read()
        return DownloadedEnhancementResume(filename=filename, content_type=content_type, body=body)

    def persist_submission(
        self,
        *,
        file_path: Path,
        original_filename: str,
        content_type: str | None,
        candidate_name: str,
        candidate_email_address: str,
        phone_number: str = "",
        candidate_uid: str = "",
    ) -> StoredEnhancementSubmission | None:
        if not self.is_configured():
            return None

        timestamp = datetime.now(timezone.utc)
        candidate_id = uuid4().hex
        safe_filename = _sanitize_filename(original_filename)
        object_key = (
            f"{self.s3_prefix}/{_s3_folder_date(timestamp)}/"
            f"{candidate_id}-{safe_filename}"
        )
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

        resume_link = _build_console_resume_link(self.bucket_name, object_key, self.aws_region)
        table = self._create_dynamodb_resource().Table(self.table_name)
        table.put_item(
            Item={
                "candidate_id": candidate_id,
                "candidate_name": candidate_name.strip(),
                "candidate_email_address": candidate_email_address.strip(),
                "phone_number": phone_number.strip(),
                "candidate_uid": candidate_uid.strip(),
                "candidate_resume_link": resume_link,
                "candidate_submitted_date": timestamp.isoformat(),
            }
        )

        return StoredEnhancementSubmission(
            candidate_id=candidate_id,
            bucket_name=self.bucket_name,
            object_key=object_key,
            resume_link=resume_link,
            candidate_submitted_date=timestamp.isoformat(),
        )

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
