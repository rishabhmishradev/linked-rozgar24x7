from __future__ import annotations

from types import SimpleNamespace

from fastapi.testclient import TestClient

import app.api_server as api_server


class _FakeAtsStore:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def persist_submission(self, **kwargs: object) -> object:
        self.calls.append(kwargs)
        return object()


def test_try_persist_ats_submission_uses_ats_store(monkeypatch, tmp_path) -> None:
    temp_resume = tmp_path / "resume.pdf"
    temp_resume.write_bytes(b"%PDF-1.4")
    fake_store = _FakeAtsStore()

    class _FakeAtsSubmissionStore:
        @classmethod
        def from_env(cls) -> _FakeAtsStore:
            return fake_store

    monkeypatch.setattr(api_server, "AtsSubmissionStore", _FakeAtsSubmissionStore)

    api_server._try_persist_ats_submission(
        file_path=temp_resume,
        original_filename="resume.pdf",
        content_type="application/pdf",
        target_role="Backend Engineer",
        jd_text="Python and FastAPI",
    )

    assert len(fake_store.calls) == 1
    assert fake_store.calls[0]["original_filename"] == "resume.pdf"
    assert fake_store.calls[0]["target_role"] == "Backend Engineer"
    assert fake_store.calls[0]["jd_text"] == "Python and FastAPI"
    assert fake_store.calls[0]["source"] == "ats_analysis"


def test_submit_for_all_resume_endpoint_uses_enhancement_store(monkeypatch) -> None:
    client = TestClient(api_server.app)

    def _fake_persist(**kwargs: object) -> SimpleNamespace:
        assert kwargs["candidate_name"] == "Ava Candidate"
        assert kwargs["candidate_email_address"] == "ava@example.com"
        assert kwargs["phone_number"] == "9876543210"
        assert kwargs["original_filename"] == "resume.pdf"
        return SimpleNamespace(
            candidate_id="cand-123",
            bucket_name="rozgar-enhancement-resume",
            object_key="uploads/resume-enhancement/2026-04-26/cand-123-resume.pdf",
            candidate_submitted_date="2026-04-26T12:00:00+00:00",
            resume_link="https://example.com/resume.pdf",
        )

    monkeypatch.setattr(api_server, "_persist_enhancement_submission", _fake_persist)

    response = client.post(
        "/api/v1/improve/submit",
        data={
            "candidate_name": "Ava Candidate",
            "candidate_email_address": "ava@example.com",
            "phone_number": "9876543210",
        },
        files={"resume_file": ("resume.pdf", b"%PDF-1.4", "application/pdf")},
    )

    assert response.status_code == 200
    assert response.json() == {
        "ok": True,
        "candidate_id": "cand-123",
        "bucket_name": "rozgar-enhancement-resume",
        "object_key": "uploads/resume-enhancement/2026-04-26/cand-123-resume.pdf",
        "candidate_submitted_date": "2026-04-26T12:00:00+00:00",
        "resume_link": "https://example.com/resume.pdf",
    }


def test_submit_iiitb_resume_endpoint_uses_iiitb_store(monkeypatch) -> None:
    client = TestClient(api_server.app)

    def _fake_persist(**kwargs: object) -> SimpleNamespace:
        assert kwargs["candidate_name"] == "Rahul Sharma"
        assert kwargs["candidate_email_address"] == "rahul@example.com"
        assert kwargs["phone_number"] == "+919876543210"
        assert kwargs["job_role"] == "AI Engineer"
        assert kwargs["passport_number"] == "A1234567"
        assert kwargs["aadhar_card_number"] == "123412341234"
        assert kwargs["pan_card_number"] == "ABCDE1234F"
        files = kwargs["files"]
        assert isinstance(files, dict)
        assert set(files.keys()) == {
            "resume",
            "aadhar_card",
            "pan_card",
            "tenth-marksheet",
            "twelfth-marksheet",
            "university-marksheet",
        }
        return SimpleNamespace(
            candidate_id="iiitb_20260518_8f3a2c1d",
            bucket_name="iiitb-resume-and-candidate-details",
            object_key="18/05/2026/rahul-sharma-iiitb-20260518-8f3a2c1d/resume/resume.pdf",
            candidate_submitted_date="2026-05-18 17:00 IST",
            resume_link="https://example.com/iiitb/resume.pdf",
        )

    monkeypatch.setattr(api_server, "_persist_iiitb_candidate_submission", _fake_persist)

    response = client.post(
        "/api/v1/improve/submit",
        data={
            "candidate_name": "Rahul Sharma",
            "candidate_email_address": "rahul@example.com",
            "phone_number": "+919876543210",
            "company_slug": "iiitb",
            "job_role": "AI Engineer",
            "aadhar_card_number": "123412341234",
            "pan_card_number": "ABCDE1234F",
            "passport_number": "A1234567",
        },
        files={
            "resume_file": ("resume.pdf", b"%PDF-1.4", "application/pdf"),
            "aadhar_card_file": ("aadhar.pdf", b"%PDF-1.4", "application/pdf"),
            "pan_card_file": ("pan.pdf", b"%PDF-1.4", "application/pdf"),
            "tenth_marksheet_file": ("tenth.pdf", b"%PDF-1.4", "application/pdf"),
            "twelfth_marksheet_file": ("twelfth.pdf", b"%PDF-1.4", "application/pdf"),
            "university_marksheet_file": ("university.pdf", b"%PDF-1.4", "application/pdf"),
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "ok": True,
        "candidate_id": "iiitb_20260518_8f3a2c1d",
        "bucket_name": "iiitb-resume-and-candidate-details",
        "object_key": "18/05/2026/rahul-sharma-iiitb-20260518-8f3a2c1d/resume/resume.pdf",
        "resume_link": "https://example.com/iiitb/resume.pdf",
        "candidate_submitted_date": "2026-05-18 17:00 IST",
    }


def test_candidates_endpoint_returns_enhancement_rows(monkeypatch) -> None:
    client = TestClient(api_server.app)

    class _FakeEnhancementStore:
        def list_submissions(self, *, limit: int = 200) -> list[dict[str, str]]:
            assert limit == 200
            return [
                {
                    "candidate_id": "cand-123",
                    "candidate_name": "Ava Candidate",
                    "candidate_email_address": "ava@example.com",
                    "phone_number": "9876543210",
                    "candidate_submitted_date": "2026-04-26T12:00:00+00:00",
                    "resume_link": "https://example.com/resume.pdf",
                    "bucket_name": "rozgar-enhancement-resume",
                    "s3_key": "uploads/resume-enhancement/2026-04-26/cand-123.pdf",
                }
            ]

    class _FakeEnhancementSubmissionStore:
        @classmethod
        def from_env(cls) -> _FakeEnhancementStore:
            return _FakeEnhancementStore()

    monkeypatch.setattr(api_server, "EnhancementSubmissionStore", _FakeEnhancementSubmissionStore)

    response = client.get("/api/candidates")

    assert response.status_code == 200
    assert response.json()["candidates"][0]["candidate_id"] == "cand-123"


def test_ats_submissions_endpoint_returns_rows(monkeypatch) -> None:
    client = TestClient(api_server.app)

    class _FakeAtsStore:
        def list_submissions(self, *, limit: int = 200) -> list[dict[str, str]]:
            assert limit == 200
            return [
                {
                    "submission_id": "sub-123",
                    "analysis_mode": "jd",
                    "bucket_name": "rozgar-uploaded-resume",
                    "created_at": "2026-04-26T12:00:00+00:00",
                    "job_description": "Build APIs",
                    "job_role": "Backend Engineer",
                    "resume_link": "https://example.com/resume.pdf",
                    "source": "ats_analysis",
                    "s3_key": "uploads/ats-submissions/2026-04-26/sub-123.pdf",
                }
            ]

    class _FakeAtsSubmissionStore:
        @classmethod
        def from_env(cls) -> _FakeAtsStore:
            return _FakeAtsStore()

    monkeypatch.setattr(api_server, "AtsSubmissionStore", _FakeAtsSubmissionStore)

    response = client.get("/api/ats/submissions")

    assert response.status_code == 200
    assert response.json()["submissions"][0]["submission_id"] == "sub-123"
