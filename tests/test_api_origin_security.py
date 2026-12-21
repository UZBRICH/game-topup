from fastapi.testclient import TestClient

from app.main import app


def test_api_mutations_reject_cross_origin_requests():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Origin": "https://attacker.example"},
        )
    assert response.status_code == 403
    assert response.json()["detail"] == "Cross-origin API requests are not allowed"


def test_api_mutations_reject_cross_site_fetch_metadata_without_origin():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Sec-Fetch-Site": "cross-site"},
        )
    assert response.status_code == 403


def test_api_mutations_accept_same_origin_browser_requests():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Origin": "http://testserver", "Sec-Fetch-Site": "same-origin"},
        )
    assert response.status_code == 200
    assert response.json() == {"authenticated": False}


def test_api_responses_are_not_cacheable():
    with TestClient(app) as client:
        response = client.get("/api/auth/me")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "private, no-store"


def test_api_mutations_reject_sibling_subdomain_origin():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Origin": "https://attacker.example.test"},
        )
    assert response.status_code == 403


def test_api_mutations_reject_opaque_null_origin():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={"Origin": "null"},
        )
    assert response.status_code == 403


def test_api_mutations_reject_same_site_but_cross_origin_fetch_metadata():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/logout",
            headers={
                "Origin": "https://attacker.example",
                "Sec-Fetch-Site": "same-site",
            },
        )
    assert response.status_code == 403
