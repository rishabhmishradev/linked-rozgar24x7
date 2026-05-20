from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import app.storage.iiitb_candidate_details_store as iiitb_candidate_details_store
from app.storage.iiitb_candidate_details_store import IiitbCandidateDetailsStore


class _FakeS3Client:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def upload_fileobj(self, fileobj, bucket: str, key: str, ExtraArgs: dict[str, str] | None = None) -> None:
        self.calls.append(
            {
                "body": fileobj.read(),
                "bucket": bucket,
                "key": key,
                "extra_args": ExtraArgs or {},
            }
        )


class _FakeTable:
    def __init__(self) -> None:
        self.items: list[dict[str, object]] = []

    def put_item(self, Item: dict[str, object]) -> None:
        self.items.append(Item)


class _FakeDynamoResource:
    def __init__(self, table: _FakeTable) -> None:
        self._table = table
        self.table_name: str | None = None

    def Table(self, table_name: str) -> _FakeTable:
        self.table_name = table_name
        return self._table


def test_persist_submission_uploads_all_iiitb_documents_and_stores_candidate_details(tmp_path: Path, monkeypatch) -> None:
    file_specs = {
        "resume": "resume.pdf",
        "aadhar_card": "aadhar.pdf",
        "pan_card": "pan.pdf",
        "tenth-marksheet": "tenth.pdf",
        "twelfth-marksheet": "twelfth.pdf",
        "university-marksheet": "university.pdf",
    }
    files: dict[str, dict[str, object]] = {}
    for key, filename in file_specs.items():
        path = tmp_path / filename
        path.write_bytes(f"{key}-bytes".encode("utf-8"))
        files[key] = {
            "file_path": path,
            "original_filename": filename,
            "content_type": "application/pdf",
        }

    fake_s3 = _FakeS3Client()
    fake_table = _FakeTable()
    fake_dynamo = _FakeDynamoResource(fake_table)

    store = IiitbCandidateDetailsStore(
        bucket_name="iiitb-resume-and-candidate-details",
        table_name="iiitb_candidate_details",
        aws_region="us-east-1",
    )

    class _FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            instant = datetime(2026, 5, 18, 11, 30, 0, tzinfo=timezone.utc)
            if tz is None:
                return instant.replace(tzinfo=None)
            return instant.astimezone(tz)

    monkeypatch.setattr(iiitb_candidate_details_store, "datetime", _FixedDatetime)
    monkeypatch.setattr(store, "_create_s3_client", lambda: fake_s3)
    monkeypatch.setattr(store, "_create_dynamodb_resource", lambda: fake_dynamo)

    stored = store.persist_submission(
        candidate_name="Rahul Sharma",
        candidate_email_address="rahul@example.com",
        phone_number="+919876543210",
        job_role="AI Engineer",
        passport_number="A1234567",
        aadhar_card_number="123412341234",
        pan_card_number="ABCDE1234F",
        files=files,
    )

    assert stored is not None
    assert fake_dynamo.table_name == "iiitb_candidate_details"
    assert len(fake_s3.calls) == 6
    assert len(fake_table.items) == 1

    item = fake_table.items[0]
    assert item["candidate_id"].startswith("iiitb_20260518_")
    assert item["company_slug"] == "iiitb"
    assert item["candidate_name"] == "Rahul Sharma"
    assert item["candidate_email_address"] == "rahul@example.com"
    assert item["phone_number"] == "+919876543210"
    assert item["job_role"] == "AI Engineer"
    assert item["aadhar_card_no"] == "XXXX-XXXX-1234"
    assert item["pan_card_no"] == "ABCDE****F"
    assert item["passport_no"] == "A1234567"
    assert item["submitted_date"] == "2026-05-18 17:00 IST"
    assert item["submitted_date_folder"] == "18/05/2026"
    assert item["created_at"] == "2026-05-18 17:00 IST"
    assert item["updated_at"] == "2026-05-18 17:00 IST"
    assert item["status"] == "submitted"
    assert item["resume_file_size_bytes"] > 0
    assert item["resume_link"].startswith("https://s3.console.aws.amazon.com/s3/object/iiitb-resume-and-candidate-details")
    assert item["aadhar_card_doc_link"].startswith("https://s3.console.aws.amazon.com/s3/object/iiitb-resume-and-candidate-details")
    assert item["pan_card_doc_link"].startswith("https://s3.console.aws.amazon.com/s3/object/iiitb-resume-and-candidate-details")
    assert item["10th_marksheet_doc_link"].startswith("https://s3.console.aws.amazon.com/s3/object/iiitb-resume-and-candidate-details")
    assert item["12th_marksheet_doc_link"].startswith("https://s3.console.aws.amazon.com/s3/object/iiitb-resume-and-candidate-details")
    assert item["university_marksheet_doc_link"].startswith("https://s3.console.aws.amazon.com/s3/object/iiitb-resume-and-candidate-details")

    upload_keys = [str(call["key"]) for call in fake_s3.calls]
    assert all(key.startswith("18/05/2026/rahul-sharma-iiitb-20260518-") for key in upload_keys)
    assert any("/resume/resume.pdf" in key for key in upload_keys)
    assert stored.bucket_name == "iiitb-resume-and-candidate-details"
    assert stored.object_key.startswith("18/05/2026/rahul-sharma-iiitb-20260518-")
    assert stored.candidate_submitted_date == "2026-05-18 17:00 IST"
