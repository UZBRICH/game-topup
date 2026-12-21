import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.web import catalog
from app.web.catalog import Package


def test_demo_order_can_be_created_and_tracked_by_checkout_contact(monkeypatch):
    async def sample_override(game_slug):
        assert game_slug == "pubg-mobile"
        return [Package("pubg-60", "60 UC", 23456)]

    async def allow_rate_limit(*args, **kwargs):
        return None

    from app.api import demo_orders

    monkeypatch.setattr(catalog, "list_packages", sample_override)
    monkeypatch.setattr(demo_orders, "enforce_demo_order_rate_limit", allow_rate_limit)
    with TestClient(app) as client:
        created = client.post(
            "/api/demo/orders",
            json={
                "game": "pubg-mobile",
                "package_id": "pubg-60",
                "account": {"player_id": "123456789"},
                "contact": {"phone": "+998901234567", "email": None},
                "payment_method": "demo",
                "language": "en",
            },
        )

        assert created.status_code == 201
        order = created.json()
        assert order["demo"] is True
        assert order["status"] == "demo_created"
        assert order["payment_status"] == "not_processed"
        assert order["total_uzs"] == 23456
        assert order["order_number"].startswith("GT-")

        tracked = client.post(
            "/api/demo/orders/track",
            json={"order_number": order["order_number"], "contact": "+998901234567"},
        )
        assert tracked.status_code == 410


def test_demo_order_rejects_unknown_packages_without_saving():
    with TestClient(app) as client:
        response = client.post(
            "/api/demo/orders",
            json={
                "game": "pubg-mobile",
                "package_id": "not-a-real-package",
                "account": {"player_id": "123456789"},
                "contact": {"phone": "+998901234567"},
                "payment_method": "demo",
                "language": "uz",
            },
        )
    assert response.status_code == 404


def test_demo_order_rejects_promo_codes_without_creating_an_order(monkeypatch):
    from app.api import demo_orders

    async def sample_override(game_slug):
        assert game_slug == "pubg-mobile"
        return [Package("pubg-60", "60 UC", 23456)]

    async def rate_limit_must_not_run(*args, **kwargs):
        raise AssertionError("Promo requests must be rejected before rate limiting or persistence")

    monkeypatch.setattr(catalog, "list_packages", sample_override)
    monkeypatch.setattr(demo_orders, "enforce_demo_order_rate_limit", rate_limit_must_not_run)
    with TestClient(app) as client:
        response = client.post(
            "/api/demo/orders",
            json={
                "game": "pubg-mobile",
                "package_id": "pubg-60",
                "account": {"player_id": "123456789"},
                "contact": {"phone": "+998901234567"},
                "payment_method": "demo",
                "promo_code": "SAVE10",
                "language": "en",
            },
        )

    assert response.status_code == 422
    assert response.json()["detail"] == "Promo codes are not enabled in demo mode"


def test_demo_order_rejects_mismatched_game_account_fields():
    with TestClient(app) as client:
        response = client.post(
            "/api/demo/orders",
            json={
                "game": "mobile-legends",
                "package_id": "ml-86",
                "account": {"player_id": "123456789"},
                "contact": {"email": "player@example.com"},
                "payment_method": "demo",
                "language": "en",
            },
        )
    assert response.status_code == 422


def test_private_order_and_operator_apis_reject_anonymous_visitors():
    with TestClient(app) as client:
        assert client.get("/api/account/orders").status_code == 401
        assert client.get("/api/admin/orders").status_code == 401
        assert client.get("/api/support/tickets").status_code == 401
        assert client.get("/api/admin/support/tickets").status_code == 401
        assert client.get("/api/admin/catalog/packages").status_code == 401
        assert client.get("/api/admin/analytics").status_code == 401
        assert client.get("/api/admin/orders?limit=25&offset=25&q=pubg").status_code == 401
        ticket_id = "00000000-0000-0000-0000-000000000001"
        assert client.post("/api/support/tickets", json={
            "subject": "Need help", "message": "Please help with my demo order."
        }).status_code == 401
        assert client.post(f"/api/support/tickets/{ticket_id}/messages", json={
            "message": "Any update?"
        }).status_code == 401
        assert client.post(f"/api/admin/support/tickets/{ticket_id}/messages", json={
            "message": "We are reviewing this."
        }).status_code == 401
        assert client.patch(f"/api/admin/support/tickets/{ticket_id}/status", json={
            "status": "closed"
        }).status_code == 401
        assert client.patch("/api/admin/catalog/packages/pubg-mobile/pubg-60", json={
            "price_uzs": 1000
        }).status_code == 401


def test_demo_order_request_accepts_explicit_demo_payment_method():
    from app.api.demo_orders import DemoOrderRequest

    payload = DemoOrderRequest(
        game="pubg-mobile",
        package_id="pubg-60",
        account={"player_id": "123456789"},
        contact={"phone": None, "email": None},
        payment_method="demo",
        language="en",
    )
    assert payload.payment_method == "demo"



def test_guest_demo_orders_have_a_per_contact_repeat_limit(monkeypatch):
    import asyncio
    from datetime import datetime, timezone

    from fastapi import HTTPException

    from app.api import demo_orders
    from app.api.demo_orders import DemoOrderRequest

    async def sample_override(game_slug):
        assert game_slug == "pubg-mobile"
        return [Package("pubg-60", "60 UC", 23456)]

    class FakeSession:
        def __init__(self):
            self.created_count = 0

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, traceback):
            return False

        async def scalar(self, statement):
            return self.created_count

        def add(self, order):
            self.created_count += 1
            order.created_at = datetime.now(timezone.utc)

        async def commit(self):
            pass

        async def refresh(self, order):
            pass

    session = FakeSession()
    rate_limit_calls = []

    async def allow_rate_limit(identity, **kwargs):
        rate_limit_calls.append(identity)

    monkeypatch.setattr(catalog, "list_packages", sample_override)
    monkeypatch.setattr(demo_orders, "SessionLocal", lambda: session)
    monkeypatch.setattr(demo_orders, "enforce_demo_order_rate_limit", allow_rate_limit)
    payload = DemoOrderRequest(
        game="pubg-mobile",
        package_id="pubg-60",
        account={"player_id": "123456789"},
        contact={"phone": "+998 (99) 123-45-67", "email": "player@example.com"},
        payment_method="demo",
        language="en",
    )

    async def submit_orders():
        statuses = []
        for _ in range(4):
            try:
                await demo_orders.create_demo_order(payload, None)
                statuses.append(201)
            except HTTPException as error:
                statuses.append(error.status_code)
                assert error.detail == (
                    "Too many demo orders. Please wait before trying again."
                )
        return statuses

    assert asyncio.run(submit_orders()) == [201, 201, 201, 429]
    assert rate_limit_calls.count("phone:998991234567") == 4
    assert rate_limit_calls.count("email:player@example.com") == 4


def test_demo_order_rejects_malformed_phone_numbers(monkeypatch):
    import asyncio

    from fastapi import HTTPException
    from app.api import demo_orders
    from app.api.demo_orders import DemoOrderRequest

    async def sample_override(game_slug):
        return [Package("pubg-60", "60 UC", 23456)]

    monkeypatch.setattr(catalog, "list_packages", sample_override)
    payload = DemoOrderRequest(
        game="pubg-mobile",
        package_id="pubg-60",
        account={"player_id": "123456789"},
        contact={"phone": "abc", "email": "player@example.com"},
        payment_method="demo",
        language="en",
    )

    try:
        asyncio.run(demo_orders.create_demo_order(payload, None))
    except HTTPException as error:
        assert error.status_code == 422
        assert error.detail == "Invalid phone number"
    else:
        raise AssertionError("Malformed phone number should be rejected")


@pytest.mark.parametrize("method", ["click", "payme"])
def test_demo_order_request_rejects_unavailable_live_payment_methods(method):
    from pydantic import ValidationError
    from app.api.demo_orders import DemoOrderRequest

    with pytest.raises(ValidationError):
        DemoOrderRequest(
            game="pubg-mobile",
            package_id="pubg-60",
            account={"player_id": "123456789"},
            contact={"phone": "+998901234567"},
            payment_method=method,
            language="en",
        )
