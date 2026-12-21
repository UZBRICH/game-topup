import json
import asyncio
from pathlib import Path

from fastapi.testclient import TestClient

from app import main as main_module
from app.main import app
from app.telegram.demo_catalog import GAMES, TEXT

ROOT = Path(__file__).resolve().parents[1]


def test_demo_catalog_has_eight_entries_and_valid_sample_packages():
    assert len(GAMES) == 8
    package_ids = []
    preview_only = {"clash-of-clans", "telegram", "standoff-2"}
    for slug, game in GAMES.items():
        assert game["name"]
        if slug in preview_only:
            assert game["packages"] == []
            assert game["cover"]
            continue
        assert game["packages"]
        for package_id, name, price in game["packages"]:
            package_ids.append(package_id)
            assert name
            assert isinstance(price, int) and price > 0
    assert len(package_ids) == len(set(package_ids))


def test_bot_and_mini_app_use_the_same_demo_catalog():
    data = json.loads(
        (ROOT / "app" / "web" / "static" / "data" / "demo-catalog.json").read_text(
            encoding="utf-8"
        )
    )
    assert set(GAMES) == {game["slug"] for game in data["games"]}
    for game in data["games"]:
        bot_packages = GAMES[game["slug"]]["packages"]
        assert bot_packages == [
            (item["id"], item["name"], item["price_uzs"]) for item in game["packages"]
        ]


def test_bot_copy_supports_all_three_languages_and_marks_demo():
    assert set(TEXT) == {"uz", "ru", "en"}
    for language in TEXT.values():
        assert "DEMO" in language["preview"] or "ДЕМО" in language["preview"]
        assert "welcome" in language
        assert "coming_soon" in language


def test_telegram_mini_app_page_is_rendered_with_embedding_policy():
    with TestClient(app) as client:
        response = client.get("/uz/miniapp")
    assert response.status_code == 200
    assert "telegram-web-app.js" in response.text
    assert "frame-ancestors https://web.telegram.org" in response.headers["content-security-policy"]
    assert 'name="robots" content="noindex"' in response.text


def test_webhook_rejects_requests_when_bot_is_not_configured():
    with TestClient(app) as client:
        response = client.post("/telegram/webhook", json={"update_id": 1})
    assert response.status_code == 503


def test_webhook_rejects_incorrect_secret_when_configured():
    with TestClient(app) as client:
        app.state.telegram_bot = object()
        app.state.telegram_dispatcher = object()
        app.state.telegram_webhook_secret = "expected-secret"
        try:
            response = client.post(
                "/telegram/webhook",
                headers={"X-Telegram-Bot-Api-Secret-Token": "wrong-secret"},
                json={"update_id": 1},
            )
            assert response.status_code == 403
        finally:
            app.state.telegram_bot = None
            app.state.telegram_dispatcher = None
            app.state.telegram_webhook_secret = None


def test_telegram_mini_app_exposes_private_order_history_controls():
    with TestClient(app) as client:
        page = client.get("/uz/miniapp")
        script = client.get("/static/js/miniapp.js").text
    assert page.status_code == 200
    assert 'id="orders-list"' in page.text
    assert 'id="orders-refresh"' in page.text
    assert "/api/miniapp/orders" in script
    assert "renderMiniappOrder" in script
    assert "textContent" in script


def test_miniapp_support_routes_reuse_verified_account_ticket_workflows(monkeypatch):
    from uuid import uuid4

    from app.api import telegram_support
    from app.api.telegram_account import require_miniapp_account

    user_id = uuid4()

    async def fake_list(account):
        assert account["user_id"] == user_id
        return {"tickets": []}

    async def fake_create(payload, account):
        assert account["user_id"] == user_id
        assert payload.subject == "Need help"
        return {"id": "ticket-1", "status": "open"}

    async def fake_reply(ticket_id, payload, account):
        assert account["user_id"] == user_id
        assert str(ticket_id) == "00000000-0000-0000-0000-000000000001"
        return {"id": str(ticket_id), "status": "open"}

    monkeypatch.setattr(telegram_support, "my_support_tickets", fake_list)
    monkeypatch.setattr(telegram_support, "create_support_ticket", fake_create)
    monkeypatch.setattr(telegram_support, "reply_to_own_ticket", fake_reply)
    app.dependency_overrides[require_miniapp_account] = lambda: {"user_id": user_id}
    try:
        with TestClient(app) as client:
            listed = client.get("/api/miniapp/support/tickets")
            created = client.post("/api/miniapp/support/tickets", json={
                "subject": "Need help", "message": "Please help with my order."
            })
            replied = client.post(
                "/api/miniapp/support/tickets/00000000-0000-0000-0000-000000000001/messages",
                json={"message": "Any update?"},
            )
        assert listed.status_code == 200 and listed.json() == {"tickets": []}
        assert listed.headers["cache-control"] == "private, no-store"
        assert created.status_code == 201 and created.json()["status"] == "open"
        assert replied.status_code == 201 and replied.json()["status"] == "open"
    finally:
        app.dependency_overrides.pop(require_miniapp_account, None)


def test_miniapp_support_ui_is_available_in_all_languages():
    with TestClient(app) as client:
        for language in ("uz", "ru", "en"):
            page = client.get(f"/{language}/miniapp")
            assert page.status_code == 200
            assert 'id="miniapp-support-form"' in page.text
            assert 'id="miniapp-support-tickets"' in page.text


def test_miniapp_demo_order_creation_requires_verified_telegram_account(monkeypatch):
    from uuid import uuid4

    from app.api import telegram_demo_orders
    from app.api.telegram_account import require_miniapp_account

    user_id = uuid4()

    async def fake_create(payload, account):
        assert account["user_id"] == user_id
        assert account["phone_number"] == "+998901234567"
        assert payload.game == "mobile-legends"
        assert payload.account == {"user_id": "12345678", "zone_id": "1234"}
        assert payload.payment_method == "demo"
        return {
            "order_number": "GT-DEMO123",
            "status": "demo_created",
            "total_uzs": 15000,
            "payment_status": "not_processed",
            "message": "Demo order saved. No payment was made.",
            "demo": True,
        }

    monkeypatch.setattr(telegram_demo_orders, "create_demo_order", fake_create)
    app.dependency_overrides[require_miniapp_account] = lambda: {
        "user_id": user_id, "phone_number": "+998901234567"
    }
    try:
        with TestClient(app) as client:
            response = client.post("/api/miniapp/demo/orders", json={
                "game": "mobile-legends",
                "package_id": "ml-86",
                "account": {"user_id": "12345678", "zone_id": "1234"},
                "contact": {"phone": None, "email": None},
                "payment_method": "demo",
                "language": "en",
            })
        assert response.status_code == 201
        assert response.headers["cache-control"] == "private, no-store"
        assert response.json()["demo"] is True
        assert response.json()["payment_status"] == "not_processed"
    finally:
        app.dependency_overrides.pop(require_miniapp_account, None)


def test_miniapp_order_form_has_game_specific_fields_and_demo_only_action():
    with TestClient(app) as client:
        page = client.get("/en/miniapp")
        script = client.get("/static/js/miniapp.js").text
    assert page.status_code == 200
    assert 'id="player-fields"' in page.text
    assert 'id="save-demo-order-button"' in page.text
    assert 'payment_method: "demo"' in script
    assert "GAME_ACCOUNT_FIELDS" in script
    assert "/api/miniapp/demo/orders" in script


def test_telegram_webhook_registration_retries_after_a_transient_failure(monkeypatch):
    calls = []

    class FakeBot:
        async def set_webhook(self, **kwargs):
            calls.append(kwargs)
            if len(calls) == 1:
                raise ConnectionError("temporary Telegram API network failure")

    async def no_wait(_seconds):
        return None

    monkeypatch.setattr(main_module.asyncio, "sleep", no_wait)

    async def scenario():
        await main_module._register_telegram_webhook(
            FakeBot(),
            webhook_url="https://example.test/telegram/webhook",
            webhook_secret="test-secret",
            allowed_updates=["message"],
        )

    asyncio.run(scenario())

    assert len(calls) == 2
    assert calls[0] == calls[1]
    assert calls[1]["url"] == "https://example.test/telegram/webhook"



def test_telegram_webhook_registration_stops_on_permanent_api_rejection(monkeypatch):
    from aiogram.exceptions import TelegramBadRequest

    calls = []

    class FakeBot:
        async def set_webhook(self, **kwargs):
            calls.append(kwargs)
            raise TelegramBadRequest(method="setWebhook", message="invalid webhook URL")

    async def no_wait(_seconds):
        raise AssertionError("Permanent Telegram API errors must not be retried")

    monkeypatch.setattr(main_module.asyncio, "sleep", no_wait)

    async def scenario():
        await main_module._register_telegram_webhook(
            FakeBot(),
            webhook_url="https://example.test/telegram/webhook",
            webhook_secret="test-secret",
            allowed_updates=["message"],
        )

    asyncio.run(scenario())
    assert len(calls) == 1
