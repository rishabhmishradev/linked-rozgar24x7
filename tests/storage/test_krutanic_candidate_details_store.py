from app.storage.krutanic_candidate_details_store import KrutanicCandidateDetailsStore


def test_normalize_submission_item_includes_linkedin_apify_snapshot() -> None:
    store = KrutanicCandidateDetailsStore(
        bucket_name="test-bucket",
        table_name="test-table",
        aws_region="us-east-1",
    )

    normalized = store._normalize_submission_item(  # noqa: SLF001
        {
            "candidate_id": "krutanic_20260520_demo",
            "candidate_name": "A Candidate",
            "candidate_email_address": "candidate@example.com",
            "phone_number": "9999999999",
            "job_role": "Software Engineer",
            "linkedin_profile_link": "https://www.linkedin.com/in/demo",
            "linkedin_profile_status": "fetched",
            "linkedin_profile_fetched_at": "2026-05-20 09:30 IST",
            "linkedin_profile_error": "",
            "linkedin_profile_data": {
                "headline": "Software Engineer",
                "location": {"display_text": "Bengaluru, Karnataka, India"},
            },
            "submitted_date": "2026-05-20 09:31 IST",
            "resume_link": "https://s3.console.aws.amazon.com/s3/object/test-bucket?region=us-east-1&bucketType=general&prefix=folder/resume.pdf",
            "resume_file_size_bytes": 1234,
        }
    )

    assert normalized["linkedin_profile_status"] == "fetched"
    assert normalized["linkedin_profile_fetched_at"] == "2026-05-20 09:30 IST"
    assert normalized["linkedin_profile_data"]["headline"] == "Software Engineer"
