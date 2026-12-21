from uuid import UUID

from fastapi.testclient import TestClient

from app.main import app


def test_admin_analytics_rejects_anonymous_visitors():
    with TestClient(app) as client:
        response = client.get("/api/admin/analytics")
    assert response.status_code == 401


def test_admin_support_inbox_rejects_anonymous_visitors():
    with TestClient(app) as client:
        response = client.get("/api/admin/support/tickets")
    assert response.status_code == 401


def test_admin_support_reply_rejects_anonymous_visitors():
    ticket_id = UUID("00000000-0000-0000-0000-000000000001")
    with TestClient(app) as client:
        response = client.post(
            f"/api/admin/support/tickets/{ticket_id}/messages",
            json={"message": "This request must not reach the support handler."},
        )
    assert response.status_code == 401


def test_admin_support_status_change_rejects_anonymous_visitors():
    ticket_id = UUID("00000000-0000-0000-0000-000000000001")
    with TestClient(app) as client:
        response = client.patch(
            f"/api/admin/support/tickets/{ticket_id}/status",
            json={"status": "closed"},
        )
    assert response.status_code == 401
