import re

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.web import catalog
from app.web.catalog import Package


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_packages(monkeypatch):
    async def fake(slug):
        return [Package("p1", "Starter", 15000), Package("p2", "<script>alert(1)</script>", 1250000)]

    monkeypatch.setattr(catalog, "list_packages", fake)


def test_demo_catalog_packages_render_and_can_continue(client):
    html = client.get("/en/games/pubg-mobile").text
    assert "60 UC" in html
    assert 'data-price="15000"' in html
    assert re.search(r"<button[^>]*data-continue[^>]*disabled", html)


def test_packages_render_with_uzs_prices_per_language(client, sample_packages):
    assert "15\u00a0000\u00a0UZS" in client.get("/en/games/roblox").text
    assert "15\u00a0000\u00a0soʻm" in client.get("/uz/games/roblox").text
    assert "1\u00a0250\u00a0000\u00a0сум" in client.get("/ru/games/roblox").text


def test_package_data_attributes_carry_integer_prices(client, sample_packages):
    html = client.get("/en/games/roblox").text
    assert 'data-price="15000"' in html and 'data-price="1250000"' in html


def test_package_names_are_escaped(client, sample_packages):
    html = client.get("/en/games/roblox").text
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


@pytest.mark.parametrize(
    ("slug", "expected"),
    [
        ("pubg-mobile", ["player_id"]),
        ("mobile-legends", ["user_id", "zone_id"]),
        ("free-fire", ["player_id"]),
        ("roblox", ["username"]),
        ("brawl-stars", ["player_tag"]),
        ("clash-of-clans", []),
        ("telegram", []),
        ("standoff-2", []),
    ],
)
def test_game_account_fields(client, slug, expected):
    html = client.get(f"/en/games/{slug}").text
    names = re.findall(r'<input class="input" id="acct-\w+" name="(\w+)"', html)
    assert names == expected


def test_new_catalog_entries_are_preview_only(client):
    clash = client.get("/en/games/clash-of-clans").text
    telegram = client.get("/en/games/telegram").text
    standoff = client.get("/en/games/standoff-2").text
    assert "Packages are not available yet" in clash
    assert "Packages are not available yet" in telegram
    assert "Packages are not available yet" in standoff
    assert 'id="acct-username"' not in telegram


def test_preview_only_entries_do_not_render_account_inputs(client):
    for slug in ("clash-of-clans", "telegram", "standoff-2"):
        html = client.get(f"/en/games/{slug}").text
        assert 'id="acct-' not in html
        assert 'data-continue disabled' in html


def test_requested_game_covers_are_rendered_in_website_and_miniapp(client):
    home = client.get("/en/").text
    miniapp_js = client.get("/static/js/miniapp.js").text
    catalog = client.get("/static/data/demo-catalog.json").json()
    covers = {game["slug"]: game.get("cover") for game in catalog["games"]}
    assert "down-logo1.png" in home
    assert "/static/images/games/mobile-legends.svg" in home
    assert "/static/images/games/clash-of-clans.svg" in home
    assert "/static/images/games/telegram.svg" in home
    assert covers["pubg-mobile"].endswith("down-logo1.png")
    assert covers["mobile-legends"] == "/static/images/games/mobile-legends.svg"
    assert covers["clash-of-clans"] == "/static/images/games/clash-of-clans.svg"
    assert covers["telegram"] == "/static/images/games/telegram.svg"
    assert "featured-game-logo" in miniapp_js


def test_checkout_offers_demo_payment_choices_without_starting_payment(client):
    html = client.get("/en/checkout").text
    assert sorted(re.findall(r'name="payment" value="(\w+)"', html)) == ["click", "payme"]
    assert "<form" in html and not re.search(r"<form[^>]*\saction=", html)
    assert "Choosing Click or Payme does not start a payment" in html
    assert "data-status-title" in html and "data-order-number" in html


def test_registration_requires_twelve_character_password(client):
    html = client.get("/en/account/register").text
    assert re.search(r'id="reg-password"[^>]*minlength="12"', html)


def test_every_form_in_the_storefront_posts_nowhere(client):
    for page in ("track", "support", "account/login", "account/register", "checkout"):
        html = client.get(f"/en/{page}").text
        assert not re.search(r"<form[^>]*\saction=", html)


def test_account_and_tracking_pages_show_private_order_history_ui(client):
    account = client.get("/en/account").text
    tracking = client.get("/en/track").text
    admin = client.get("/en/admin").text
    assert 'data-account-phone' in account
    assert 'data-order-history' in account
    assert 'data-order-history' in tracking
    assert '<form' not in tracking
    assert 'data-admin-dashboard' in admin


@pytest.mark.parametrize(
    ("lang", "search_label", "refresh_label"),
    [
        ("uz", "Buyurtmalarni qidirish", "Yangilash"),
        ("ru", "Поиск заказов", "Обновить"),
        ("en", "Search orders", "Refresh"),
    ],
)
def test_operator_dashboard_has_localized_search_filters_and_metrics(client, lang, search_label, refresh_label):
    html = client.get(f"/{lang}/admin").text
    assert 'data-admin-search' in html
    assert 'data-admin-filter' in html
    assert 'data-admin-metrics' in html
    assert 'data-admin-refresh' in html
    assert 'data-admin-previous' in html
    assert 'data-admin-next' in html
    assert search_label in html
    assert refresh_label in html


def test_operator_dashboard_search_uses_safe_text_rendering(client):
    script = client.get("/static/js/admin.js").text
    assert "URLSearchParams" in script
    assert "textContent" in script
    assert "innerHTML" not in script



def test_catalogue_shows_real_package_availability_and_sort_controls(client):
    html = client.get("/en/").text
    assert 'data-available="true"' in html
    assert 'data-available="false"' in html
    assert "Sample packages available" in html
    assert "Coming soon" in html
    assert 'data-sort' in html and 'data-reset' in html
    script = client.get("/static/js/catalog.js").text
    assert "data-search-text" in script or "searchText" in script
    assert 'sort.value === "available"' in script


@pytest.mark.parametrize(
    ("slug", "field_name", "hint", "numeric"),
    [
        ("pubg-mobile", "player_id", "field.hint.player_id", True),
        ("free-fire", "player_id", "field.hint.player_id", True),
        ("mobile-legends", "user_id", "field.hint.ml_user_id", True),
        ("mobile-legends", "zone_id", "field.hint.ml_zone_id", True),
        ("roblox", "username", "field.hint.roblox_username", False),
        ("brawl-stars", "player_tag", "field.hint.player_tag", False),
    ],
)
def test_game_account_fields_have_contextual_hints_and_mobile_input_modes(client, slug, field_name, hint, numeric):
    for lang in ("uz", "ru", "en"):
        html = client.get(f"/{lang}/games/{slug}").text
        assert f'id="acct-{field_name}-hint"' in html
        assert hint not in html
        assert 'aria-describedby="acct-' + field_name + '-hint"' in html
        if numeric:
            assert f'id="acct-{field_name}"' in html
            assert 'inputmode="numeric"' in html


def test_checkout_displays_server_confirmed_demo_total_after_order_creation(client):
    script = client.get("/static/js/checkout.js").text
    assert "result.total_uzs" in script
    assert "formatUzs(result.total_uzs" in script
