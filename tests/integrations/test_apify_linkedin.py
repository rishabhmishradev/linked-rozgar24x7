from app.integrations.apify_linkedin import (
    build_sync_dataset_items_url,
    normalize_linkedin_profile_payload,
    normalize_linkedin_profile_url,
)


def test_normalize_linkedin_profile_url_canonicalizes_public_profile() -> None:
    assert (
        normalize_linkedin_profile_url("linkedin.com/in/satyanadella/?trk=public_profile")
        == "https://www.linkedin.com/in/satyanadella"
    )


def test_build_sync_dataset_items_url_reuses_token_query_param() -> None:
    runs_url = (
        "https://api.apify.com/v2/acts/harvestapi~linkedin-profile-scraper/runs"
        "?token=abc123"
    )

    assert (
        build_sync_dataset_items_url(runs_url)
        == "https://api.apify.com/v2/acts/harvestapi~linkedin-profile-scraper/run-sync-get-dataset-items"
        "?token=abc123&format=json&clean=true"
    )


def test_normalize_linkedin_profile_payload_extracts_core_fields() -> None:
    payload = normalize_linkedin_profile_payload(
        {
            "id": "profile-1",
            "publicIdentifier": "satyanadella",
            "linkedinUrl": "https://www.linkedin.com/in/satyanadella",
            "firstName": "Satya",
            "lastName": "Nadella",
            "headline": "Chairman and CEO at Microsoft",
            "about": "Leading Microsoft.",
            "topSkills": "Leadership • Product",
            "connectionsCount": 500,
            "followerCount": 1000,
            "location": {
                "linkedinText": "Seattle, Washington, United States",
                "countryCode": "US",
                "parsed": {
                    "country": "United States",
                    "state": "Washington",
                    "city": "Seattle",
                },
            },
            "currentPosition": [{"companyName": "Microsoft"}],
            "experience": [
                {
                    "position": "CEO",
                    "companyName": "Microsoft",
                    "duration": "10 yrs",
                    "employmentType": "Full-time",
                }
            ],
        }
    )

    assert payload["full_name"] == "Satya Nadella"
    assert payload["headline"] == "Chairman and CEO at Microsoft"
    assert payload["location"]["city"] == "Seattle"
    assert payload["current_positions"] == [
        {
            "company_name": "Microsoft",
            "company_linkedin_url": "",
        }
    ]
    assert payload["experience"][0]["company_name"] == "Microsoft"

