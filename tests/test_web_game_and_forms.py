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


def test_without_a_catalog_the_game_page_is_honest_and_cannot_continue(client):
    html = client.get("/en/games/pubg-mobile").text
    assert "Packages are not available yet" in html
    assert 'type="radio"' not in html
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
    ],
)
def test_game_account_fields(client, slug, expected):
    html = client.get(f"/en/games/{slug}").text
    names = re.findall(r'<input class="input" id="acct-\w+" name="(\w+)"', html)
    assert names == expected


def test_checkout_offers_only_click_and_payme_and_posts_nowhere(client):
    html = client.get("/en/checkout").text
    assert sorted(re.findall(r'name="payment" value="(\w+)"', html)) == ["click", "payme"]
    assert "<form" in html and not re.search(r"<form[^>]*\saction=", html)
    assert "Online payment is not enabled yet" in html


def test_registration_requires_twelve_character_password(client):
    html = client.get("/en/account/register").text
    assert re.search(r'id="reg-password"[^>]*minlength="12"', html)


def test_every_form_in_the_storefront_posts_nowhere(client):
    for page in ("track", "support", "account/login", "account/register", "checkout"):
        html = client.get(f"/en/{page}").text
        assert not re.search(r"<form[^>]*\saction=", html)
