from fastapi.testclient import TestClient

from app.main import app


def test_demo_order_can_be_created_and_tracked_by_checkout_contact():
    with TestClient(app) as client:
        created = client.post(
            "/api/demo/orders",
            json={
                "game": "pubg-mobile",
                "package_id": "pubg-60",
                "account": {"player_id": "123456789"},
                "contact": {"phone": "+998901234567", "email": None},
                "payment_method": "click",
                "language": "en",
            },
        )

        assert created.status_code == 201
        order = created.json()
        assert order["demo"] is True
        assert order["status"] == "demo_created"
        assert order["payment_status"] == "not_processed"
        assert order["total_uzs"] == 15000
        assert order["order_number"].startswith("GT-")

        tracked = client.post(
            "/api/demo/orders/track",
            json={
                "order_number": order["order_number"],
                "contact": "+998901234567",
            },
        )
        assert tracked.status_code == 200
        assert tracked.json()["order_number"] == order["order_number"]
        assert tracked.json()["game"] == "PUBG Mobile"
        assert tracked.json()["demo"] is True

        wrong_contact = client.post(
            "/api/demo/orders/track",
            json={
                "order_number": order["order_number"],
                "contact": "+998901111111",
            },
        )
        assert wrong_contact.status_code == 404


def test_demo_order_rejects_unknown_packages_without_saving():
    with TestClient(app) as client:
        response = client.post(
            "/api/demo/orders",
            json={
                "game": "pubg-mobile",
                "package_id": "not-a-real-package",
                "account": {"player_id": "123456789"},
                "contact": {"phone": "+998901234567"},
                "payment_method": "payme",
                "language": "uz",
            },
        )
    assert response.status_code == 404


def test_demo_order_rejects_mismatched_game_account_fields():
    with TestClient(app) as client:
        response = client.post(
            "/api/demo/orders",
            json={
                "game": "mobile-legends",
                "package_id": "ml-86",
                "account": {"player_id": "123456789"},
                "contact": {"email": "player@example.com"},
                "payment_method": "click",
                "language": "en",
            },
        )
    assert response.status_code == 422
