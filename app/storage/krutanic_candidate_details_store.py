"""Persist Krutanic candidate details and resume documents to S3 and DynamoDB."""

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


_DEFAULT_AWS_REGION = "us-east-1"
_DEFAULT_DDB_TABLE = "krutanic_candidate_details"
_DEFAULT_S3_BUCKET = "krutanic-canididate-doc-and-details"
_DEFAULT_S3_PREFIX = ""
_DEFAULT_TIMEZONE = ZoneInfo("Asia/Kolkata")
_FILENAME_SANITIZE_RE = re.compile(r"[^A-Za-z0-9._-]+")
_FOLDER_SANITIZE_RE = re.compile(r"[^A-Za-z0-9-]+")


@dataclass(frozen=True)
class StoredKrutanicCandidateDetails:
    candidate_id: str
    bucket_name: str
    object_key: str
    resume_link: str
    candidate_submitted_date: str


@dataclass(frozen=True)
class DownloadedKrutanicDocument:
    filename: str
    content_type: str
    body: bytes


def _sanitize_filename(filename: str) -> str:
    cleaned = _FILENAME_SANITIZE_RE.sub("_", Path(filename).name).strip("._")
    return cleaned or "document"


def _sanitize_folder_component(value: str) -> str:
    cleaned = _FOLDER_SANITIZE_RE.sub("-", value.strip().lower()).strip("-")
    return cleaned or "candidate"


def _guess_content_type(filename: str, fallback: str | None) -> str:
    if fallback and fallback.strip():
        return fallback.strip()
    guessed, _ = mimetypes.guess_type(filename)
    return guessed or "application/octet-stream"


def _build_console_link(bucket_name: str, object_key: str, aws_region: str | None) -> str:
    safe_region = (aws_region or _DEFAULT_AWS_REGION).strip() or _DEFAULT_AWS_REGION
    encoded_key = quote(object_key, safe="")
    return (
        f"https://s3.console.aws.amazon.com/s3/object/{bucket_name}"
        f"?region={safe_region}&bucketType=general&prefix={encoded_key}"
    )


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


def _format_display_timestamp(timestamp: datetime) -> str:
    return timestamp.astimezone(_DEFAULT_TIMEZONE).strftime("%Y-%m-%d %H:%M IST")


def _format_folder_date(timestamp: datetime) -> str:
    return timestamp.astimezone(_DEFAULT_TIMEZONE).strftime("%d/%m/%Y")


def _generate_candidate_id(timestamp: datetime) -> str:
    date_fragment = timestamp.astimezone(_DEFAULT_TIMEZONE).strftime("%Y%m%d")
    return f"krutanic_{date_fragment}_{uuid4().hex[:8]}"


class KrutanicCandidateDetailsStore:
    """Uploads Krutanic candidate resumes to S3 and stores metadata in DynamoDB."""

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
        self.s3_prefix = (s3_prefix or "").strip().strip("/")
        self.aws_region = (aws_region or "").strip() or None

    @classmethod
    def from_env(cls) -> "KrutanicCandidateDetailsStore":
        return cls(
            bucket_name=os.getenv("KRUTANIC_CANDIDATE_DETAILS_S3_BUCKET", _DEFAULT_S3_BUCKET),
            table_name=os.getenv("KRUTANIC_CANDIDATE_DETAILS_DDB_TABLE", _DEFAULT_DDB_TABLE),
            s3_prefix=os.getenv("KRUTANIC_CANDIDATE_DETAILS_S3_PREFIX", _DEFAULT_S3_PREFIX),
            aws_region=os.getenv("AWS_REGION", _DEFAULT_AWS_REGION),
        )

    def is_configured(self) -> bool:
        return bool(self.bucket_name and self.table_name)

    def list_submissions(self, *, limit: int = 200) -> list[dict[str, Any]]:
        if not self.is_configured():
            return []

        table = self._create_dynamodb_resource().Table(self.table_name)
        items = self._scan_table_items(table, limit=limit)
        normalized = [self._normalize_submission_item(dict(item)) for item in items]
        normalized.sort(key=lambda row: str(row.get("submitted_date") or ""), reverse=True)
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
        return self._normalize_submission_item(dict(item))

    def persist_submission(
        self,
        *,
        candidate_name: str,
        candidate_email_address: str,
        phone_number: str,
        job_role: str,
        linkedin_profile_link: str,
        linkedin_profile_data: dict[str, Any] | None = None,
        linkedin_profile_status: str = "",
        linkedin_profile_fetched_at: str = "",
        linkedin_profile_error: str = "",
        candidate_uid: str = "",
        file_path: Path,
        original_filename: str,
        content_type: str | None = None,
    ) -> StoredKrutanicCandidateDetails | None:
        if not self.is_configured():
            return None

        timestamp = datetime.now(timezone.utc)
        candidate_id = _generate_candidate_id(timestamp)
        submitted_date = _format_display_timestamp(timestamp)
        submitted_date_folder = _format_folder_date(timestamp)
        candidate_folder = _sanitize_folder_component(f"{candidate_name}-{candidate_id}")
        safe_filename = _sanitize_filename(original_filename)
        key_parts = [part for part in (self.s3_prefix, submitted_date_folder, candidate_folder, "resume", safe_filename) if part]
        object_key = "/".join(key_parts)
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

        resume_link = _build_console_link(self.bucket_name, object_key, self.aws_region)
        resume_file_size_bytes = file_path.stat().st_size if file_path.exists() else 0

        item: dict[str, Any] = {
            "candidate_id": candidate_id,
            "company_slug": "krutanic",
            "candidate_name": candidate_name.strip(),
            "candidate_email_address": candidate_email_address.strip(),
            "phone_number": phone_number.strip(),
            "job_role": job_role.strip(),
            "linkedin_profile_link": linkedin_profile_link.strip(),
            "submitted_date": submitted_date,
            "submitted_date_folder": submitted_date_folder,
            "created_at": submitted_date,
            "updated_at": submitted_date,
            "status": "submitted",
            "resume_link": resume_link,
            "resume_file_size_bytes": resume_file_size_bytes,
            "linkedin_profile_data": dict(linkedin_profile_data or {}),
            "linkedin_profile_status": linkedin_profile_status.strip(),
            "linkedin_profile_fetched_at": linkedin_profile_fetched_at.strip(),
            "linkedin_profile_error": linkedin_profile_error.strip(),
        }
        cleaned_candidate_uid = candidate_uid.strip()
        if cleaned_candidate_uid:
            item["candidate_uid"] = cleaned_candidate_uid

        table = self._create_dynamodb_resource().Table(self.table_name)
        table.put_item(Item=item)

        return StoredKrutanicCandidateDetails(
            candidate_id=candidate_id,
            bucket_name=self.bucket_name,
            object_key=object_key,
            resume_link=resume_link,
            candidate_submitted_date=submitted_date,
        )

    def download_submission(self, candidate_id: str) -> DownloadedKrutanicDocument | None:
        record = self.get_submission(candidate_id)
        if record is None:
            return None

        resume_link = str(record.get("resume_link") or "").strip()
        if not resume_link:
            return None

        link_parts = _extract_console_link_parts(resume_link)
        if not link_parts:
            return None

        bucket_name, object_key = link_parts
        s3_client = self._create_s3_client()
        response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
        filename = Path(object_key).name or f"{candidate_id}-resume"
        content_type = str(response.get("ContentType") or _guess_content_type(filename, None))
        body = response["Body"].read()
        return DownloadedKrutanicDocument(filename=filename, content_type=content_type, body=body)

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

    def _normalize_submission_item(self, item: dict[str, Any]) -> dict[str, Any]:
        resume_link = str(item.get("resume_link") or "").strip()
        object_key = ""
        bucket_name = self.bucket_name
        if resume_link:
            parsed = _extract_console_link_parts(resume_link)
            if parsed:
                bucket_name, object_key = parsed

        normalized = {
            "candidate_id": str(item.get("candidate_id") or "").strip(),
            "company_slug": str(item.get("company_slug") or "krutanic").strip() or "krutanic",
            "candidate_name": str(item.get("candidate_name") or "").strip(),
            "candidate_email_address": str(item.get("candidate_email_address") or "").strip(),
            "phone_number": str(item.get("phone_number") or "").strip(),
            "job_role": str(item.get("job_role") or "").strip(),
            "linkedin_profile_link": str(item.get("linkedin_profile_link") or "").strip(),
            "submitted_date": str(item.get("submitted_date") or "").strip(),
            "submitted_date_folder": str(item.get("submitted_date_folder") or "").strip(),
            "created_at": str(item.get("created_at") or "").strip(),
            "updated_at": str(item.get("updated_at") or "").strip(),
            "status": str(item.get("status") or "submitted").strip() or "submitted",
            "resume_link": resume_link,
            "resume_file_size_bytes": int(item.get("resume_file_size_bytes") or 0),
            "bucket_name": str(bucket_name or self.bucket_name).strip(),
            "s3_key": object_key,
            "linkedin_profile_data": dict(item.get("linkedin_profile_data") or {}),
            "linkedin_profile_status": str(item.get("linkedin_profile_status") or "").strip(),
            "linkedin_profile_fetched_at": str(item.get("linkedin_profile_fetched_at") or "").strip(),
            "linkedin_profile_error": str(item.get("linkedin_profile_error") or "").strip(),
        }
        candidate_uid = str(item.get("candidate_uid") or "").strip()
        if candidate_uid:
            normalized["candidate_uid"] = candidate_uid
        return normalized

    def _create_s3_client(self) -> Any:
        boto3 = importlib.import_module("boto3")
        return boto3.client("s3", region_name=self.aws_region)

    def _create_dynamodb_resource(self) -> Any:
        boto3 = importlib.import_module("boto3")
        return boto3.resource("dynamodb", region_name=self.aws_region)
