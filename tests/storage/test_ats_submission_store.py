from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import app.storage.ats_submission_store as ats_submission_store
from app.storage.ats_submission_store import AtsSubmissionStore, normalize_submission_item


class _FakeS3Client:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []
        self.objects: dict[tuple[str, str], dict[str, object]] = {}

    def upload_fileobj(self, fileobj, bucket: str, key: str, ExtraArgs: dict[str, str] | None = None) -> None:
        self.calls.append(
            {
                "body": fileobj.read(),
                "bucket": bucket,
                "key": key,
                "extra_args": ExtraArgs or {},
            }
        )

    def get_object(self, Bucket: str, Key: str) -> dict[str, object]:
        return self.objects[(Bucket, Key)]


class _FakeTable:
    def __init__(self) -> None:
        self.items: list[dict[str, object]] = []

    def put_item(self, Item: dict[str, object]) -> None:
        self.items.append(Item)

    def scan(self, Limit: int | None = None, **_: object) -> dict[str, object]:
        limit = Limit or len(self.items)
        return {"Items": self.items[:limit]}

    def get_item(self, Key: dict[str, object]) -> dict[str, object]:
        target_submission_id = str(Key["submission_id"])
        for item in self.items:
            if item.get("submission_id") == target_submission_id:
                return {"Item": item}
        return {}


class _FakeDynamoResource:
    def __init__(self, table: _FakeTable) -> None:
        self._table = table
        self.table_name: str | None = None

    def Table(self, table_name: str) -> _FakeTable:
        self.table_name = table_name
        return self._table


def test_persist_submission_uploads_file_and_stores_metadata(tmp_path: Path, monkeypatch) -> None:
    resume_path = tmp_path / "Senior Resume 2026.pdf"
    resume_path.write_bytes(b"resume-pdf-bytes")

    fake_s3 = _FakeS3Client()
    fake_table = _FakeTable()
    fake_dynamo = _FakeDynamoResource(fake_table)

    store = AtsSubmissionStore(
        bucket_name="resume-agent-test-app-files",
        table_name="resume-agent-test-ats-submissions",
        s3_prefix="uploads/ats-submissions",
        aws_region="us-east-1",
    )

    monkeypatch.setattr(store, "_create_s3_client", lambda: fake_s3)
    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)

    stored = store.persist_submission(
        file_path=resume_path,
        original_filename="Senior Resume 2026.pdf",
        content_type="application/pdf",
        target_role="Data Engineer",
        jd_text="Build and maintain batch and streaming pipelines on AWS.",
    )

    assert stored is not None
    assert fake_dynamo.table_name == "resume-agent-test-ats-submissions"
    assert len(fake_s3.calls) == 1
    assert len(fake_table.items) == 1

    s3_call = fake_s3.calls[0]
    item = fake_table.items[0]

    assert s3_call["body"] == b"resume-pdf-bytes"
    assert s3_call["bucket"] == "resume-agent-test-app-files"
    assert str(s3_call["key"]).startswith("uploads/ats-submissions/")
    assert "/2026/" not in str(s3_call["key"])
    assert len(str(s3_call["key"]).split("/")) == 4
    assert s3_call["extra_args"] == {
        "ContentType": "application/pdf",
        "ServerSideEncryption": "AES256",
    }

    assert set(item.keys()) == {
        "submission_id",
        "analysis_mode",
        "bucket_name",
        "created_at",
        "job_description",
        "job_role",
        "resume_link",
        "source",
    }
    assert item["submission_id"] == stored.submission_id
    assert item["bucket_name"] == "resume-agent-test-app-files"
    assert item["resume_link"] == stored.resume_link
    assert item["resume_link"].startswith("https://s3.console.aws.amazon.com/s3/object/resume-agent-test-app-files")
    assert item["job_role"] == "Data Engineer"
    assert item["job_description"] == "Build and maintain batch and streaming pipelines on AWS."
    assert item["analysis_mode"] == "jd"
    assert item["source"] == "ats_analysis"


def test_persist_submission_skips_when_store_is_not_configured(tmp_path: Path) -> None:
    resume_path = tmp_path / "resume.pdf"
    resume_path.write_bytes(b"resume-pdf-bytes")

    store = AtsSubmissionStore(bucket_name=None, table_name=None)

    stored = store.persist_submission(
        file_path=resume_path,
        original_filename="resume.pdf",
        content_type="application/pdf",
        target_role="",
        jd_text="",
    )

    assert stored is None


def test_persist_submission_uses_india_date_for_s3_prefix(tmp_path: Path, monkeypatch) -> None:
    resume_path = tmp_path / "resume.pdf"
    resume_path.write_bytes(b"resume-pdf-bytes")

    fake_s3 = _FakeS3Client()
    fake_table = _FakeTable()
    fake_dynamo = _FakeDynamoResource(fake_table)

    store = AtsSubmissionStore(
        bucket_name="resume-agent-test-app-files",
        table_name="resume-agent-test-ats-submissions",
        s3_prefix="uploads/ats-submissions",
        aws_region="ap-south-1",
    )

    class _FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            instant = datetime(2026, 4, 28, 20, 15, 0, tzinfo=timezone.utc)
            if tz is None:
                return instant.replace(tzinfo=None)
            return instant.astimezone(tz)

    monkeypatch.setattr(ats_submission_store, "datetime", _FixedDatetime)
    monkeypatch.setattr(store, "_create_s3_client", lambda: fake_s3)
    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)

    stored = store.persist_submission(
        file_path=resume_path,
        original_filename="resume.pdf",
        content_type="application/pdf",
        target_role="Backend Engineer",
        jd_text="Build APIs on AWS.",
    )

    assert stored is not None
    assert str(fake_s3.calls[0]["key"]).startswith("uploads/ats-submissions/2026-04-29/")


def test_from_env_uses_project_defaults_when_ats_env_is_missing(monkeypatch) -> None:
    monkeypatch.delenv("ATS_UPLOADS_S3_BUCKET", raising=False)
    monkeypatch.delenv("ATS_UPLOADS_DDB_TABLE", raising=False)
    monkeypatch.delenv("ATS_UPLOADS_S3_PREFIX", raising=False)
    monkeypatch.delenv("AWS_REGION", raising=False)

    store = AtsSubmissionStore.from_env()

    assert store.bucket_name == "rozgar-uploaded-resume"
    assert store.table_name == "resume-ats-submission"
    assert store.s3_prefix == "uploads/ats-submissions"
    assert store.aws_region == "ap-south-1"
    assert store.is_configured() is True


def test_normalize_submission_item_reduces_legacy_rows_to_requested_fields() -> None:
    normalized = normalize_submission_item(
        {
            "submission_id": "abc123",
            "analysis_mode": "",
            "bucket_name": "rozgar-uploaded-resume",
            "created_at": "2026-04-18T12:00:00+00:00",
            "content_type": "application/pdf",
            "document_link": "s3://rozgar-uploaded-resume/uploads/ats-submissions/2026-04-18/abc123-resume.pdf",
            "file_size_bytes": 1024,
            "jd_text": "Build APIs on AWS.",
            "job_description": "",
            "job_role": "",
            "object_key": "uploads/ats-submissions/2026-04-18/abc123-resume.pdf",
            "original_filename": "resume.pdf",
            "resume_link": "",
            "source": "",
            "target_role": "Backend Engineer",
        },
        aws_region="ap-south-1",
    )

    assert normalized == {
        "submission_id": "abc123",
        "analysis_mode": "jd",
        "bucket_name": "rozgar-uploaded-resume",
        "created_at": "2026-04-18T12:00:00+00:00",
        "job_description": "Build APIs on AWS.",
        "job_role": "Backend Engineer",
        "resume_link": "https://s3.console.aws.amazon.com/s3/object/rozgar-uploaded-resume?region=ap-south-1&bucketType=general&prefix=uploads%2Fats-submissions%2F2026-04-18%2Fabc123-resume.pdf",
        "source": "ats_analysis",
    }


def test_list_submissions_sorts_rows_and_includes_s3_key(monkeypatch) -> None:
    fake_table = _FakeTable()
    fake_table.items = [
        {
            "submission_id": "older",
            "bucket_name": "rozgar-uploaded-resume",
            "created_at": "2026-04-18T12:00:00+00:00",
            "job_role": "Backend Engineer",
            "job_description": "Build APIs",
            "resume_link": "s3://rozgar-uploaded-resume/uploads/ats-submissions/2026-04-18/older.pdf",
            "source": "ats_analysis",
        },
        {
            "submission_id": "newer",
            "bucket_name": "rozgar-uploaded-resume",
            "created_at": "2026-04-19T12:00:00+00:00",
            "job_role": "Data Engineer",
            "job_description": "Build pipelines",
            "resume_link": "s3://rozgar-uploaded-resume/uploads/ats-submissions/2026-04-19/newer.pdf",
            "source": "ats_analysis",
        },
    ]
    fake_dynamo = _FakeDynamoResource(fake_table)

    store = AtsSubmissionStore(
        bucket_name="rozgar-uploaded-resume",
        table_name="resume-ats-submission",
        s3_prefix="uploads/ats-submissions",
        aws_region="ap-south-1",
    )

    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)

    rows = store.list_submissions(limit=20)

    assert [row["submission_id"] for row in rows] == ["newer", "older"]
    assert rows[0]["s3_key"] == "uploads/ats-submissions/2026-04-19/newer.pdf"


def test_download_submission_returns_file_bytes(monkeypatch) -> None:
    fake_table = _FakeTable()
    fake_table.items = [
        {
            "submission_id": "sub-123",
            "bucket_name": "rozgar-uploaded-resume",
            "created_at": "2026-04-19T12:00:00+00:00",
            "job_role": "Backend Engineer",
            "job_description": "Build APIs",
            "resume_link": "s3://rozgar-uploaded-resume/uploads/ats-submissions/2026-04-19/sub-123.pdf",
            "source": "ats_analysis",
        }
    ]
    fake_dynamo = _FakeDynamoResource(fake_table)
    fake_s3 = _FakeS3Client()
    fake_s3.objects[("rozgar-uploaded-resume", "uploads/ats-submissions/2026-04-19/sub-123.pdf")] = {
        "ContentType": "application/pdf",
        "Body": BytesIO(b"pdf-bytes"),
    }

    store = AtsSubmissionStore(
        bucket_name="rozgar-uploaded-resume",
        table_name="resume-ats-submission",
        s3_prefix="uploads/ats-submissions",
        aws_region="ap-south-1",
    )

    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)
    monkeypatch.setattr(store, "_create_s3_client", lambda: fake_s3)

    download = store.download_submission("sub-123")

    assert download is not None
    assert download.filename == "sub-123.pdf"
    assert download.content_type == "application/pdf"
    assert download.body == b"pdf-bytes"
