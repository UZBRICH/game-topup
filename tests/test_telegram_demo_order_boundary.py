from uuid import uuid4

from fastapi.testclient import TestClient

from app.api import telegram_demo_orders
from app.api.telegram_account import require_miniapp_account
from app.main import app


def test_miniapp_rejects_real_payment_methods_before_order_creation(monkeypatch):
    user_id = uuid4()
    called = False

    async def fake_create(payload, account):
        nonlocal called
        called = True
        raise AssertionError("A non-demo Mini App order must never be persisted")

    monkeypatch.setattr(telegram_demo_orders, "create_demo_order", fake_create)
    app.dependency_overrides[require_miniapp_account] = lambda: {
        "user_id": user_id,
        "phone_number": "+998901234567",
    }
    try:
        with TestClient(app) as client:
            for payment_method in ("click", "payme"):
                response = client.post(
                    "/api/miniapp/demo/orders",
                    json={
                        "game": "pubg-mobile",
                        "package_id": "pubg-60",
                        "account": {"player_id": "123456789"},
                        "contact": {"phone": None, "email": None},
                        "payment_method": payment_method,
                        "language": "en",
                    },
                )
                assert response.status_code == 422
                assert any(
                    item.get("loc") == ["body", "payment_method"]
                    and "demo" in item.get("msg", "").lower()
                    for item in response.json()["detail"]
                )
                assert response.headers["cache-control"] == "private, no-store"
        assert called is False
    finally:
        app.dependency_overrides.pop(require_miniapp_account, None)
