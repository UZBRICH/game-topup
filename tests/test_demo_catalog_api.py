from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api import demo_orders
from app.main import app


def test_public_demo_catalog_uses_current_server_managed_prices(monkeypatch):
    async def fake_list_packages(slug):
        if slug == "pubg-mobile":
            return [SimpleNamespace(id="pubg-60", name="60 UC", price_uzs=19999)]
        return []

    monkeypatch.setattr(demo_orders.catalog, "list_packages", fake_list_packages)

    with TestClient(app) as client:
        response = client.get("/api/demo/catalog")

    assert response.status_code == 200
    assert response.headers["cache-control"] == "private, no-store"
    payload = response.json()
    assert payload["demo"] is True
    pubg = next(game for game in payload["games"] if game["slug"] == "pubg-mobile")
    assert pubg["packages"] == [
        {"id": "pubg-60", "name": "60 UC", "price_uzs": 19999}
    ]
    assert any(game["slug"] == "clash-of-clans" and game["packages"] == [] for game in payload["games"])
    assert any(game["slug"] == "standoff-2" and game["packages"] == [] for game in payload["games"])


def test_miniapp_loads_catalog_from_dynamic_demo_endpoint():
    with TestClient(app) as client:
        response = client.get("/static/js/miniapp.js")

    assert response.status_code == 200
    assert 'fetch("/api/demo/catalog", { cache: "no-store" })' in response.text
    assert "/static/data/demo-catalog.json" not in response.text
