from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import app.storage.enhancement_submission_store as enhancement_submission_store
from app.storage.enhancement_submission_store import EnhancementSubmissionStore, normalize_candidate_item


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
        target_candidate_id = str(Key["candidate_id"])
        for item in self.items:
            if item.get("candidate_id") == target_candidate_id:
                return {"Item": item}
        return {}


class _FakeDynamoResource:
    def __init__(self, table: _FakeTable) -> None:
        self._table = table
        self.table_name: str | None = None

    def Table(self, table_name: str) -> _FakeTable:
        self.table_name = table_name
        return self._table


def test_persist_submission_uploads_file_and_stores_candidate_details(tmp_path: Path, monkeypatch) -> None:
    resume_path = tmp_path / "candidate resume.pdf"
    resume_path.write_bytes(b"resume-pdf-bytes")

    fake_s3 = _FakeS3Client()
    fake_table = _FakeTable()
    fake_dynamo = _FakeDynamoResource(fake_table)

    store = EnhancementSubmissionStore(
        bucket_name="rozgar-enhancement-resume",
        table_name="resume_enhancement_details",
        s3_prefix="uploads/resume-enhancement",
        aws_region="ap-south-1",
    )

    monkeypatch.setattr(store, "_create_s3_client", lambda: fake_s3)
    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)

    stored = store.persist_submission(
        file_path=resume_path,
        original_filename="candidate resume.pdf",
        content_type="application/pdf",
        candidate_name="Jane Doe",
        candidate_email_address="jane@example.com",
        phone_number=" +91 98765 43210 ",
    )

    assert stored is not None
    assert fake_dynamo.table_name == "resume_enhancement_details"
    assert len(fake_s3.calls) == 1
    assert len(fake_table.items) == 1

    item = fake_table.items[0]

    assert set(item.keys()) == {
        "candidate_id",
        "candidate_name",
        "candidate_email_address",
        "phone_number",
        "candidate_resume_link",
        "candidate_submitted_date",
    }
    assert item["candidate_id"] == stored.candidate_id
    assert item["candidate_name"] == "Jane Doe"
    assert item["candidate_email_address"] == "jane@example.com"
    assert item["phone_number"] == "+91 98765 43210"
    assert item["candidate_resume_link"] == stored.resume_link
    assert item["candidate_resume_link"].startswith("https://s3.console.aws.amazon.com/s3/object/rozgar-enhancement-resume")
    assert item["candidate_submitted_date"] == stored.candidate_submitted_date


def test_persist_submission_skips_when_store_is_not_configured(tmp_path: Path) -> None:
    resume_path = tmp_path / "resume.pdf"
    resume_path.write_bytes(b"resume-pdf-bytes")

    store = EnhancementSubmissionStore(bucket_name=None, table_name=None)

    stored = store.persist_submission(
        file_path=resume_path,
        original_filename="resume.pdf",
        content_type="application/pdf",
        candidate_name="",
        candidate_email_address="",
    )

    assert stored is None


def test_persist_submission_uses_india_date_for_s3_prefix(tmp_path: Path, monkeypatch) -> None:
    resume_path = tmp_path / "resume.pdf"
    resume_path.write_bytes(b"resume-pdf-bytes")

    fake_s3 = _FakeS3Client()
    fake_table = _FakeTable()
    fake_dynamo = _FakeDynamoResource(fake_table)

    store = EnhancementSubmissionStore(
        bucket_name="rozgar-enhancement-resume",
        table_name="resume_enhancement_details",
        s3_prefix="uploads/resume-enhancement",
        aws_region="ap-south-1",
    )

    class _FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            instant = datetime(2026, 4, 28, 20, 15, 0, tzinfo=timezone.utc)
            if tz is None:
                return instant.replace(tzinfo=None)
            return instant.astimezone(tz)

    monkeypatch.setattr(enhancement_submission_store, "datetime", _FixedDatetime)
    monkeypatch.setattr(store, "_create_s3_client", lambda: fake_s3)
    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)

    stored = store.persist_submission(
        file_path=resume_path,
        original_filename="resume.pdf",
        content_type="application/pdf",
        candidate_name="Jane Doe",
        candidate_email_address="jane@example.com",
    )

    assert stored is not None
    assert str(fake_s3.calls[0]["key"]).startswith("uploads/resume-enhancement/2026-04-29/")


def test_normalize_candidate_item_derives_bucket_and_s3_key() -> None:
    normalized = normalize_candidate_item(
        {
            "candidate_id": "cand-123",
            "candidate_name": "Jane Doe",
            "candidate_email_address": "jane@example.com",
            "phone_number": "9999999999",
            "candidate_resume_link": "s3://rozgar-enhancement-resume/uploads/resume-enhancement/2026-04-29/cand-123.pdf",
            "candidate_submitted_date": "2026-04-29T12:00:00+00:00",
        },
        aws_region="ap-south-1",
        default_bucket_name="rozgar-enhancement-resume",
    )

    assert normalized["bucket_name"] == "rozgar-enhancement-resume"
    assert normalized["s3_key"] == "uploads/resume-enhancement/2026-04-29/cand-123.pdf"
    assert normalized["resume_link"].startswith("https://s3.console.aws.amazon.com/s3/object/rozgar-enhancement-resume")


def test_list_submissions_sorts_rows_descending(monkeypatch) -> None:
    fake_table = _FakeTable()
    fake_table.items = [
        {
            "candidate_id": "cand-1",
            "candidate_name": "Ava",
            "candidate_email_address": "ava@example.com",
            "phone_number": "123",
            "candidate_resume_link": "s3://rozgar-enhancement-resume/uploads/resume-enhancement/2026-04-18/cand-1.pdf",
            "candidate_submitted_date": "2026-04-18T12:00:00+00:00",
        },
        {
            "candidate_id": "cand-2",
            "candidate_name": "Ben",
            "candidate_email_address": "ben@example.com",
            "phone_number": "456",
            "candidate_resume_link": "s3://rozgar-enhancement-resume/uploads/resume-enhancement/2026-04-19/cand-2.pdf",
            "candidate_submitted_date": "2026-04-19T12:00:00+00:00",
        },
    ]
    fake_dynamo = _FakeDynamoResource(fake_table)

    store = EnhancementSubmissionStore(
        bucket_name="rozgar-enhancement-resume",
        table_name="resume_enhancement_details",
        s3_prefix="uploads/resume-enhancement",
        aws_region="ap-south-1",
    )

    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)

    rows = store.list_submissions(limit=20)

    assert [row["candidate_id"] for row in rows] == ["cand-2", "cand-1"]
    assert rows[0]["s3_key"] == "uploads/resume-enhancement/2026-04-19/cand-2.pdf"


def test_download_submission_returns_resume_bytes(monkeypatch) -> None:
    fake_table = _FakeTable()
    fake_table.items = [
        {
            "candidate_id": "cand-9",
            "candidate_name": "Jane Doe",
            "candidate_email_address": "jane@example.com",
            "phone_number": "9999999999",
            "candidate_resume_link": "s3://rozgar-enhancement-resume/uploads/resume-enhancement/2026-04-29/cand-9.pdf",
            "candidate_submitted_date": "2026-04-29T12:00:00+00:00",
        }
    ]
    fake_dynamo = _FakeDynamoResource(fake_table)
    fake_s3 = _FakeS3Client()
    fake_s3.objects[("rozgar-enhancement-resume", "uploads/resume-enhancement/2026-04-29/cand-9.pdf")] = {
        "ContentType": "application/pdf",
        "Body": BytesIO(b"resume-bytes"),
    }

    store = EnhancementSubmissionStore(
        bucket_name="rozgar-enhancement-resume",
        table_name="resume_enhancement_details",
        s3_prefix="uploads/resume-enhancement",
        aws_region="ap-south-1",
    )

    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)
    monkeypatch.setattr(store, "_create_s3_client", lambda: fake_s3)

    download = store.download_submission("cand-9")

    assert download is not None
    assert download.filename == "cand-9.pdf"
    assert download.content_type == "application/pdf"
    assert download.body == b"resume-bytes"
