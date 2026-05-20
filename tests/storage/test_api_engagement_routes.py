from __future__ import annotations

from fastapi.testclient import TestClient

import app.api_server as api_server


class _FakeEngagementTracker:
    def __init__(self) -> None:
        self.events = []

    def track(self, event: object) -> None:
        self.events.append(event)


def test_track_engagement_endpoint_records_page_view(monkeypatch) -> None:
    client = TestClient(api_server.app)
    fake_tracker = _FakeEngagementTracker()
    monkeypatch.setattr(api_server, "engagement_tracker", fake_tracker)

    response = client.post(
        "/api/v1/analytics/engagement",
        json={
            "event_name": "page_view",
            "page_path": "/improve/acme",
            "route_group": "/improve/:companySlug",
            "occurred_at": "2026-04-29T10:15:30Z",
            "session_id": "session-123",
            "company_slug": "acme",
            "metadata": {"has_query": False},
        },
    )

    assert response.status_code == 202
    assert response.json()["ok"] is True
    assert len(fake_tracker.events) == 1

    event = fake_tracker.events[0]
    assert event.event_name == "page_view"
    assert event.page_path == "/improve/acme"
    assert event.route_group == "/improve/:companySlug"
    assert event.company_slug == "acme"
    assert event.session_id == "session-123"
    assert event.metadata == {"has_query": False}
    assert event.occurred_at.isoformat() == "2026-04-29T10:15:30+00:00"


def test_track_engagement_endpoint_falls_back_on_invalid_timestamp(monkeypatch) -> None:
    client = TestClient(api_server.app)
    fake_tracker = _FakeEngagementTracker()
    monkeypatch.setattr(api_server, "engagement_tracker", fake_tracker)

    response = client.post(
        "/api/v1/analytics/engagement",
        json={
            "event_name": "page_view",
            "page_path": "/",
            "route_group": "/",
            "occurred_at": "not-a-timestamp",
            "session_id": "session-456",
        },
    )

    assert response.status_code == 202
    assert len(fake_tracker.events) == 1
    assert fake_tracker.events[0].occurred_at.tzinfo is not None
