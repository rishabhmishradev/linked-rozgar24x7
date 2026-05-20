"""Persist ATS uploads to S3 and DynamoDB."""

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
_DEFAULT_DDB_TABLE = "resume-ats-submission"
_DEFAULT_S3_BUCKET = "rozgar-uploaded-resume"
_DEFAULT_S3_PREFIX = "uploads/ats-submissions"
_DEFAULT_S3_FOLDER_TIMEZONE = ZoneInfo("Asia/Kolkata")
_FILENAME_SANITIZE_RE = re.compile(r"[^A-Za-z0-9._-]+")


@dataclass(frozen=True)
class StoredSubmission:
    submission_id: str
    bucket_name: str
    object_key: str
    resume_link: str

    @property
    def document_link(self) -> str:
        return self.resume_link


@dataclass(frozen=True)
class DownloadedSubmission:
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


def _resolve_storage_location(item: dict[str, Any]) -> tuple[str, str] | None:
    bucket_name = str(item.get("bucket_name") or "").strip()
    object_key = str(item.get("object_key") or "").strip()
    if bucket_name and object_key:
        return bucket_name, object_key

    resume_link_value = str(item.get("resume_link") or "").strip()
    document_link_value = str(item.get("document_link") or "").strip()
    s3_parts = _parse_s3_uri(resume_link_value) or _parse_s3_uri(document_link_value)
    console_parts = _extract_console_link_parts(resume_link_value) or _extract_console_link_parts(document_link_value)
    return s3_parts or console_parts


def normalize_submission_item(item: dict[str, Any], aws_region: str | None = None) -> dict[str, Any]:
    submission_id = str(item.get("submission_id") or "").strip()
    if not submission_id:
        raise ValueError("submission_id is required to normalize ATS submission items")

    bucket_name = str(item.get("bucket_name") or "").strip()
    object_key = str(item.get("object_key") or "").strip()
    resume_link_value = str(item.get("resume_link") or "").strip()
    document_link_value = str(item.get("document_link") or "").strip()

    if not bucket_name or not object_key:
        parsed_parts = _resolve_storage_location(item)
        if parsed_parts:
            bucket_name = bucket_name or parsed_parts[0]
            object_key = object_key or parsed_parts[1]

    if not bucket_name:
        bucket_name = _DEFAULT_S3_BUCKET

    if bucket_name and object_key:
        resume_link = _build_console_resume_link(bucket_name, object_key, aws_region)
    elif resume_link_value:
        resume_link = resume_link_value
    elif document_link_value:
        resume_link = document_link_value
    else:
        raise ValueError(f"Unable to derive resume_link for submission_id={submission_id}")

    job_description = str(item.get("job_description") or item.get("jd_text") or "").strip()
    job_role = str(item.get("job_role") or item.get("target_role") or "").strip()
    analysis_mode = str(item.get("analysis_mode") or "").strip()
    if not analysis_mode:
        analysis_mode = "jd" if job_description else "resume_only"

    source = str(item.get("source") or "ats_analysis").strip() or "ats_analysis"
    created_at = str(item.get("created_at") or "").strip()
    if not created_at:
        created_at = datetime.now(timezone.utc).isoformat()

    normalized = {
        "submission_id": submission_id,
        "analysis_mode": analysis_mode,
        "bucket_name": bucket_name,
        "created_at": created_at,
        "job_description": job_description,
        "job_role": job_role,
        "resume_link": resume_link,
        "source": source,
    }
    passthrough_fields = {
        "score": item.get("score"),
        "parsed_candidate_name": item.get("parsed_candidate_name"),
        "parsed_candidate_email": item.get("parsed_candidate_email"),
        "parsed_phone_number": item.get("parsed_phone_number"),
        "firebase_user_uid": item.get("firebase_user_uid"),
        "firebase_user_name": item.get("firebase_user_name"),
        "firebase_user_email": item.get("firebase_user_email"),
    }
    for key, value in passthrough_fields.items():
        if value not in (None, ""):
            normalized[key] = value
    return normalized


class AtsSubmissionStore:
    """Uploads ATS submission files to S3 and stores metadata in DynamoDB."""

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
    def from_env(cls) -> "AtsSubmissionStore":
        return cls(
            bucket_name=os.getenv("ATS_UPLOADS_S3_BUCKET", _DEFAULT_S3_BUCKET),
            table_name=os.getenv("ATS_UPLOADS_DDB_TABLE", _DEFAULT_DDB_TABLE),
            s3_prefix=os.getenv("ATS_UPLOADS_S3_PREFIX", _DEFAULT_S3_PREFIX),
            aws_region=os.getenv("AWS_REGION", _DEFAULT_AWS_REGION),
        )

    def is_configured(self) -> bool:
        return bool(self.bucket_name and self.table_name)

    def list_submissions(self, *, limit: int = 200) -> list[dict[str, Any]]:
        if not self.is_configured():
            return []

        table = self._create_dynamodb_resource().Table(self.table_name)
        items = self._scan_table_items(table, limit=limit)
        normalized: list[dict[str, Any]] = []
        for item in items:
            row = normalize_submission_item(dict(item), aws_region=self.aws_region)
            storage = _resolve_storage_location(dict(item))
            if storage:
                row["s3_key"] = storage[1]
            normalized.append(row)

        normalized.sort(key=lambda row: str(row.get("created_at") or ""), reverse=True)
        return normalized

    def download_submission(self, submission_id: str) -> DownloadedSubmission | None:
        record = self.get_submission(submission_id)
        if record is None:
            return None

        s3_client = self._create_s3_client()
        response = s3_client.get_object(Bucket=record["bucket_name"], Key=record["object_key"])
        filename = Path(record["object_key"]).name or f"{submission_id}.pdf"
        content_type = str(response.get("ContentType") or _guess_content_type(filename, None))
        body = response["Body"].read()
        return DownloadedSubmission(filename=filename, content_type=content_type, body=body)

    def get_submission(self, submission_id: str) -> dict[str, Any] | None:
        if not self.is_configured():
            return None

        cleaned_submission_id = str(submission_id or "").strip()
        if not cleaned_submission_id:
            return None

        table = self._create_dynamodb_resource().Table(self.table_name)
        response = table.get_item(Key={"submission_id": cleaned_submission_id})
        item = response.get("Item")
        if not item:
            return None

        row = normalize_submission_item(dict(item), aws_region=self.aws_region)
        storage = _resolve_storage_location(dict(item))
        if storage:
            row["bucket_name"] = storage[0]
            row["object_key"] = storage[1]
            row["s3_key"] = storage[1]
        return row

    def persist_submission(
        self,
        *,
        file_path: Path,
        original_filename: str,
        content_type: str | None,
        target_role: str,
        jd_text: str,
        source: str = "ats_analysis",
        score: int | None = None,
        parsed_candidate_name: str = "",
        parsed_candidate_email: str = "",
        parsed_phone_number: str = "",
        firebase_user_uid: str = "",
        firebase_user_name: str = "",
        firebase_user_email: str = "",
    ) -> StoredSubmission | None:
        if not self.is_configured():
            return None

        timestamp = datetime.now(timezone.utc)
        submission_id = uuid4().hex
        safe_filename = _sanitize_filename(original_filename)
        object_key = (
            f"{self.s3_prefix}/{_s3_folder_date(timestamp)}/"
            f"{submission_id}-{safe_filename}"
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
            Item=normalize_submission_item(
                {
                    "submission_id": submission_id,
                    "created_at": timestamp.isoformat(),
                    "analysis_mode": "jd" if jd_text.strip() else "resume_only",
                    "bucket_name": self.bucket_name,
                    "job_description": jd_text.strip(),
                    "job_role": target_role.strip(),
                    "resume_link": resume_link,
                    "source": source,
                    "score": score,
                    "parsed_candidate_name": parsed_candidate_name.strip(),
                    "parsed_candidate_email": parsed_candidate_email.strip(),
                    "parsed_phone_number": parsed_phone_number.strip(),
                    "firebase_user_uid": firebase_user_uid.strip(),
                    "firebase_user_name": firebase_user_name.strip(),
                    "firebase_user_email": firebase_user_email.strip(),
                },
                aws_region=self.aws_region,
            )
        )

        return StoredSubmission(
            submission_id=submission_id,
            bucket_name=self.bucket_name,
            object_key=object_key,
            resume_link=resume_link,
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
