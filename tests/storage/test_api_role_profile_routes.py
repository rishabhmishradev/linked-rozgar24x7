from __future__ import annotations

from fastapi.testclient import TestClient

import app.api_server as api_server
from app.intelligence.ats_engine import ROLE_PROFILES, format_role_profile_label


def test_role_profiles_endpoint_returns_all_backend_roles() -> None:
    client = TestClient(api_server.app)

    response = client.get("/api/v1/role-profiles")

    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert len(payload["roles"]) == len(ROLE_PROFILES)
    assert payload["roles"][0] == {"value": "ai engineer", "label": "AI Engineer"}
    assert {"value": "it manager", "label": "IT Manager"} in payload["roles"]
    assert {"value": "ui ux designer", "label": "UI/UX Designer"} in payload["roles"]


def test_role_profile_jd_endpoint_uses_formatted_role_title() -> None:
    client = TestClient(api_server.app)

    response = client.get("/api/v1/role-profile-jd", params={"role": "ui ux designer"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert payload["role"] == "ui ux designer"
    assert payload["jd_text"].startswith(f"Job Title: {format_role_profile_label('ui ux designer')}")
