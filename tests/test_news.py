from fastapi.testclient import TestClient

from app.main import app


def test_news_operator_endpoints_require_operator_authentication():
    with TestClient(app) as client:
        for method, path in (
            ("get", "/api/admin/news"),
            ("post", "/api/admin/news"),
            ("patch", "/api/admin/news/00000000-0000-0000-0000-000000000000"),
            ("delete", "/api/admin/news/00000000-0000-0000-0000-000000000000"),
            ("post", "/api/admin/news/00000000-0000-0000-0000-000000000000/announce"),
        ):
            response = client.request(method.upper(), path, json={} if method in {"post", "patch"} else None)
            assert response.status_code in {401, 403}


def test_news_page_and_operator_editor_render_in_all_languages():
    with TestClient(app) as client:
        for lang in ("uz", "ru", "en"):
            editor = client.get(f"/{lang}/admin/news")
            assert editor.status_code == 200
            assert "data-admin-news" in editor.text
            assert 'name="robots" content="noindex"' in editor.text
