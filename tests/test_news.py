from fastapi.testclient import TestClient

from app.main import app


VALID_ARTICLE = {
    "slug": "sample-news-story",
    "category": "game_update",
    "game_slug": None,
    "cover_image_url": None,
    "featured": False,
    "status": "draft",
    "publish_at": None,
    "title_uz": "Sinov yangiligi",
    "title_ru": "Тестовая новость",
    "title_en": "Sample news story",
    "excerpt_uz": "Bu sinov maqolasi uchun qisqa tavsif.",
    "excerpt_ru": "Краткое описание для тестовой статьи.",
    "excerpt_en": "A short summary for this test article.",
    "body_uz": "Bu sinov maqolasining matni bo‘lib, kamida yigirma belgidan iborat.",
    "body_ru": "Это текст тестовой статьи длиной не менее двадцати символов.",
    "body_en": "This is the body of a test article with more than twenty characters.",
}


def test_news_operator_endpoints_require_operator_authentication():
    with TestClient(app) as client:
        for method, path in (
            ("get", "/api/admin/news"),
            ("post", "/api/admin/news"),
            ("patch", "/api/admin/news/00000000-0000-0000-0000-000000000000"),
            ("delete", "/api/admin/news/00000000-0000-0000-0000-000000000000"),
            ("post", "/api/admin/news/00000000-0000-0000-0000-000000000000/announce"),
        ):
            body = VALID_ARTICLE if method in {"post", "patch"} and path.endswith(("/api/admin/news", "000000000000")) else None
            response = client.request(method.upper(), path, json=body)
            assert response.status_code in {401, 403}


def test_news_page_and_operator_editor_render_in_all_languages():
    with TestClient(app) as client:
        for lang in ("uz", "ru", "en"):
            editor = client.get(f"/{lang}/admin/news")
            assert editor.status_code == 200
            assert "data-admin-news" in editor.text
            assert 'name="robots" content="noindex"' in editor.text
