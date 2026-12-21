import asyncio
from types import SimpleNamespace

from fastapi import Response
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api import telegram_login
from app.database import get_db
from app.main import app


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_account_api_responses_are_not_cacheable():
    with TestClient(app) as client:
        response = client.get("/api/auth/me")
    assert response.status_code == 200
    assert response.json() == {"authenticated": False}
    assert response.headers["cache-control"] == "private, no-store"


def test_cross_origin_api_mutations_are_rejected_and_not_cacheable():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Origin": "https://attacker.example"},
        )
    assert response.status_code == 403
    assert response.json()["detail"] == "Cross-origin API requests are not allowed"
    assert response.headers["cache-control"] == "private, no-store"


def test_same_origin_api_mutations_are_allowed():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Origin": "http://testserver"},
        )
    assert response.status_code == 200
    assert response.json() == {"authenticated": False}


def test_cross_site_fetch_metadata_is_rejected_without_origin():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Sec-Fetch-Site": "cross-site"},
        )
    assert response.status_code == 403


def test_same_site_but_cross_origin_fetch_metadata_is_rejected():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Sec-Fetch-Site": "same-site"},
        )
    assert response.status_code == 403


def test_non_browser_api_clients_without_origin_remain_supported():
    with TestClient(app) as client:
        response = client.post("/api/auth/logout")
    assert response.status_code == 200


def test_untrusted_host_header_is_rejected():
    with TestClient(app) as client:
        response = client.get("/health", headers={"host": "attacker.example"})
    assert response.status_code == 400


def test_configured_test_host_is_accepted():
    with TestClient(app) as client:
        response = client.get("/health", headers={"host": "testserver"})
    assert response.status_code == 200


def test_logout_clears_session_cookie_with_secure_attributes(monkeypatch):
    monkeypatch.setattr(
        telegram_login,
        "get_settings",
        lambda: SimpleNamespace(
            session_cookie_name="game_topup_session",
            cookie_secure=True,
            app_env="production",
        ),
    )
    response = Response()
    result = asyncio.run(telegram_login.logout(response))

    cookie = response.headers["set-cookie"].lower()
    assert result == {"authenticated": False}
    assert "game_topup_session=" in cookie
    assert "max-age=0" in cookie
    assert "httponly" in cookie
    assert "secure" in cookie
    assert "samesite=lax" in cookie
    assert "path=/" in cookie


def test_readiness_endpoint_runs_database_probe():
    class ProbeSession:
        def __init__(self):
            self.statements = []

        async def execute(self, statement):
            self.statements.append(str(statement))

    session = ProbeSession()

    async def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            response = client.get("/health/ready")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ok"}
    assert session.statements == ["SELECT 1"]
