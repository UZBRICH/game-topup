from fastapi.testclient import TestClient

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
