import re

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.web.games import GAMES
from app.web.i18n import LANGUAGES

PAGES = ["/", "/checkout", "/track", "/account", "/account/login", "/account/register", "/support", "/admin/support", "/admin/catalog", "/admin/analytics", "/admin/news"]


@pytest.fixture(scope="module")
def client():
    with TestClient(app, follow_redirects=False) as test_client:
        yield test_client


def test_root_redirects_to_default_language(client):
    response = client.get("/")
    assert response.status_code == 302
    assert response.headers["location"] == "/uz/"


@pytest.mark.parametrize("lang", LANGUAGES)
@pytest.mark.parametrize("page", PAGES)
def test_every_page_renders_in_every_language(client, lang, page):
    response = client.get(f"/{lang}{page}")
    assert response.status_code == 200
    assert f'<html lang="{lang}">' in response.text


def test_unsupported_language_is_not_found(client):
    assert client.get("/de/").status_code == 404


@pytest.mark.parametrize("game", GAMES, ids=lambda game: game.slug)
@pytest.mark.parametrize("lang", LANGUAGES)
def test_game_pages_exist_for_all_launch_games(client, lang, game):
    response = client.get(f"/{lang}/games/{game.slug}")
    assert response.status_code == 200
    assert game.name in response.text


def test_unknown_game_and_unknown_page_render_the_html_404(client):
    for path in ("/en/games/not-a-game", "/ru/nothing-here"):
        response = client.get(path)
        assert response.status_code == 404
        assert response.headers["content-type"].startswith("text/html")
        assert "noindex" in response.text


def test_home_lists_all_five_games_in_every_language(client):
    for lang in LANGUAGES:
        html = client.get(f"/{lang}/").text
        for game in GAMES:
            assert f'href="/{lang}/games/{game.slug}"' in html


def test_language_switcher_keeps_the_current_page(client):
    html = client.get("/ru/games/roblox").text
    assert 'href="/uz/games/roblox"' in html
    assert 'href="/en/games/roblox"' in html


def test_hreflang_and_canonical_links(client):
    html = client.get("/en/games/free-fire").text
    for code in LANGUAGES:
        assert re.search(rf'hreflang="{code}" href="http://testserver/{code}/games/free-fire"', html)
    assert 'hreflang="x-default" href="http://testserver/uz/games/free-fire"' in html
    assert 'rel="canonical" href="http://testserver/en/games/free-fire"' in html


def test_transactional_pages_are_noindex_and_catalog_pages_are_not(client):
    for page in ("/checkout", "/track", "/account", "/support", "/admin/support", "/admin/catalog", "/admin/analytics", "/admin/news"):
        assert 'name="robots" content="noindex"' in client.get(f"/uz{page}").text
    assert "noindex" not in client.get("/uz/").text
    assert "noindex" not in client.get("/uz/games/roblox").text


@pytest.mark.parametrize("page", PAGES)
def test_security_headers_and_no_inline_code(client, page):
    response = client.get(f"/en{page}")
    csp = response.headers["content-security-policy"]
    assert "script-src 'self'" in csp and "'unsafe-inline'" not in csp
    assert response.headers["x-content-type-options"] == "nosniff"
    html = response.text
    # Every <script> must load a file, so the strict CSP above never blocks the page.
    for tag in re.findall(r"<script\b[^>]*>", html):
        assert "src=" in tag
    assert not re.search(r"\sstyle=", html)
    assert not re.search(r"\son[a-z]+=", html)


def test_robots_and_sitemap(client):
    robots = client.get("/robots.txt").text
    assert "Disallow: /uz/checkout" in robots
    assert "Sitemap: http://testserver/sitemap.xml" in robots
    sitemap = client.get("/sitemap.xml").text
    for lang in LANGUAGES:
        assert f"<loc>http://testserver/{lang}/games/pubg-mobile</loc>" in sitemap


def test_backend_routes_are_not_shadowed(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/openapi.json").status_code == 200



def test_support_and_operator_tools_render_in_all_languages(client):
    for lang in LANGUAGES:
        support = client.get(f"/{lang}/support")
        inbox = client.get(f"/{lang}/admin/support")
        prices = client.get(f"/{lang}/admin/catalog")
        analytics = client.get(f"/{lang}/admin/analytics")
        news_admin = client.get(f"/{lang}/admin/news")
        assert support.status_code == inbox.status_code == prices.status_code == analytics.status_code == news_admin.status_code == 200
        assert "data-support-app" in support.text
        assert "data-support-form" in support.text
        assert "data-support-error" in support.text
        assert "data-admin-support" in inbox.text
        assert "data-admin-catalog" in prices.text
        assert "data-admin-analytics" in analytics.text
        assert "data-admin-news" in news_admin.text


def test_website_login_page_offers_telegram_one_time_code(client):
    response = client.get("/en/account/login")
    assert response.status_code == 200
    assert "Continue with Telegram" in response.text
    assert "6-digit code from Telegram" in response.text
    assert "data-login-start" in response.text
    assert "data-login-code-form" in response.text


def test_operator_analytics_page_is_localized(client):
    for lang in LANGUAGES:
        response = client.get(f"/{lang}/admin/analytics")
        assert response.status_code == 200
        assert "data-admin-analytics" in response.text
        assert "data-analytics-metrics" in response.text


def test_account_page_has_signed_in_and_sign_out_states(client):
    response = client.get("/uz/account")
    assert response.status_code == 200
    assert "data-account-session" in response.text
    assert "data-account-logout" in response.text
    assert "data-account-guest" in response.text



@pytest.mark.parametrize("lang", LANGUAGES)
def test_order_timeline_labels_are_localized_on_account_and_operator_pages(client, lang):
    account = client.get(f"/{lang}/account")
    admin = client.get(f"/{lang}/admin")
    assert account.status_code == 200
    assert admin.status_code == 200
    assert "data-timeline-title=" in account.text
    assert "data-timeline-created=" in account.text
    assert "data-timeline-status-changed=" in admin.text
    assert "data-timeline-transition=" in admin.text


@pytest.mark.parametrize("lang", LANGUAGES)
def test_account_and_tracking_pages_expose_complete_private_account_ui(client, lang):
    account = client.get(f"/{lang}/account")
    tracking = client.get(f"/{lang}/track")
    assert account.status_code == tracking.status_code == 200
    for response in (account, tracking):
        assert "data-account-member-since" in response.text
        assert "data-account-language" in response.text
        assert "data-account-retry" in response.text
        assert "data-timeline-title=" in response.text
        assert "data-account-refresh" in response.text


def test_favicon_is_served_at_the_conventional_path(client):
    response = client.get("/favicon.ico")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/svg+xml")
    assert "<svg" in response.text

@pytest.mark.parametrize("lang", LANGUAGES)
def test_checkout_offers_only_a_demo_payment_choice(client, lang):
    html = client.get(f"/{lang}/checkout").text
    assert 'value="demo"' in html
    assert 'value="click"' not in html
    assert 'value="payme"' not in html



def test_fulfillment_operator_routes_require_verified_operator_session(client):
    fulfillment_id = "00000000-0000-0000-0000-000000000001"

    listing = client.get("/api/admin/fulfillments")
    review = client.post(
        f"/api/admin/fulfillments/{fulfillment_id}/review",
        json={"reason": "Test review"},
    )

    assert listing.status_code == 401
    assert review.status_code == 401

def test_operator_fulfillment_filter_uses_known_statuses_and_bounded_pagination(client):
    schema = client.get("/openapi.json").json()
    operation = schema["paths"]["/api/admin/fulfillments"]["get"]
    parameters = {parameter["name"]: parameter for parameter in operation["parameters"]}
    status_schema = parameters["status"]["schema"]

    def enum_values(node):
        if "$ref" in node:
            name = node["$ref"].rsplit("/", 1)[-1]
            return enum_values(schema["components"]["schemas"][name])
        if "enum" in node:
            return node["enum"]
        for key in ("anyOf", "oneOf", "allOf"):
            for option in node.get(key, []):
                values = enum_values(option)
                if values:
                    return values
        return []

    allowed = enum_values(status_schema)
    assert set(allowed) == {
        "queued", "submitted", "processing", "succeeded",
        "failed", "unknown", "review_required",
    }
    assert parameters["offset"]["schema"]["maximum"] == 100000
