import asyncio
import hashlib
import hmac
import json
import time
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4
from urllib.parse import urlencode

import pytest
from pydantic import SecretStr
from fastapi import HTTPException, Response

from app.models.entities import AdminLog, DemoOrder
from app.models.telegram_identity import TelegramIdentity

from app.api import telegram_account
from app.api.telegram_account import validate_init_data


def make_init_data(token: str, user_id: int, auth_date: int) -> str:
    values = {
        "auth_date": str(auth_date),
        "query_id": "demo-query",
        "user": json.dumps({"id": user_id, "first_name": "Demo"}, separators=(",", ":")),
    }
    check_string = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    values["hash"] = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    return urlencode(values)


def test_valid_telegram_init_data_is_accepted():
    token = "123:demo-token"
    raw = make_init_data(token, 123456, 1_700_000_000)
    result = validate_init_data(raw, token, now=1_700_000_010)
    assert result["telegram_user_id"] == 123456
    assert result["first_name"] == "Demo"


def test_invalid_signature_is_rejected():
    token = "123:demo-token"
    raw = make_init_data(token, 123456, 1_700_000_000).replace("hash=", "hash=0")
    with pytest.raises(ValueError):
        validate_init_data(raw, token, now=1_700_000_010)


def test_expired_init_data_is_rejected():
    token = "123:demo-token"
    raw = make_init_data(token, 123456, 1_700_000_000)
    with pytest.raises(ValueError):
        validate_init_data(raw, token, now=1_700_100_000)



def test_signature_using_reversed_hmac_key_is_rejected():
    token = "123:demo-token"
    values = {
        "auth_date": "1700000000",
        "query_id": "demo-query",
        "user": json.dumps({"id": 123456, "first_name": "Demo"}, separators=(",", ":")),
    }
    check_string = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    wrong_secret = hmac.new(token.encode(), b"WebAppData", hashlib.sha256).digest()
    values["hash"] = hmac.new(wrong_secret, check_string.encode(), hashlib.sha256).hexdigest()
    with pytest.raises(ValueError):
        validate_init_data(urlencode(values), token, now=1_700_000_010)


def test_official_telegram_init_data_signature_example_is_accepted():
    token = "5768337691:AAH5YkoiEuPk8-FZa32hStHTqXiLPtAEhx8"
    values = {
        "auth_date": "1662771648",
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        "user": json.dumps(
            {
                "id": 279058397,
                "first_name": "Vladislav",
                "last_name": "Kibenko",
                "username": "vdkfrost",
                "language_code": "ru",
                "is_premium": True,
            },
            separators=(",", ":"),
        ),
        "hash": "c501b71e775f74ce10e377dea85a7ea24ecd640b223ea86dfe453e0eaed2e2b2",
    }
    result = validate_init_data(urlencode(values), token, now=1_662_771_658)
    assert result["telegram_user_id"] == 279058397
    assert result["first_name"] == "Vladislav"


def test_miniapp_orders_are_scoped_to_the_verified_telegram_account(monkeypatch):
    token = "123:demo-token"
    telegram_user_id = 123456
    user_id = uuid4()
    order_id = uuid4()
    now = int(time.time())
    linked = SimpleNamespace(
        telegram_user_id=telegram_user_id,
        user_id=user_id,
        phone_verified_at=datetime(2026, 12, 1, tzinfo=timezone.utc),
    )
    user = SimpleNamespace(id=user_id)
    order = SimpleNamespace(
        id=order_id,
        order_number="GT-PRIVATE1",
        game_name="PUBG Mobile",
        package_name="60 UC",
        total_uzs=15000,
        status="demo_created",
        created_at=datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc),
    )

    class FakeResult:
        def __init__(self, scalar=None, rows=None):
            self.scalar = scalar
            self.rows = rows or []

        def scalar_one_or_none(self):
            return self.scalar

        def scalars(self):
            return self

        def all(self):
            return self.rows

    class FakeSession:
        def __init__(self):
            self.demo_query = None

        async def execute(self, statement):
            entity = statement.column_descriptions[0]["entity"]
            if entity is TelegramIdentity:
                return FakeResult(scalar=linked)
            if entity is DemoOrder:
                self.demo_query = statement
                return FakeResult(rows=[order])
            if entity is AdminLog:
                return FakeResult(rows=[])
            raise AssertionError(f"Unexpected query: {entity}")

        async def get(self, model, key):
            assert key == user_id
            return user

    session = FakeSession()

    class FakeSessionContext:
        async def __aenter__(self):
            return session

        async def __aexit__(self, exc_type, exc, traceback):
            return False

    monkeypatch.setattr(
        telegram_account, "get_settings",
        lambda: SimpleNamespace(bot_token=SecretStr(token)),
    )
    monkeypatch.setattr(telegram_account, "SessionLocal", FakeSessionContext)

    raw = make_init_data(token, telegram_user_id, now)
    response_headers = Response()
    response = asyncio.run(telegram_account.miniapp_orders(response_headers, "tma " + raw))

    assert response_headers.headers["cache-control"] == "private, no-store"
    assert response["registered"] is True
    assert len(response["orders"]) == 1
    saved = response["orders"][0]
    assert saved["order_number"] == "GT-PRIVATE1"
    assert saved["total_uzs"] == 15000
    assert saved["timeline"][0]["to_status"] == "demo_created"
    assert "account_data" not in saved
    assert "contact_phone" not in saved
    assert "contact_email" not in saved
    assert user_id in session.demo_query.compile().params.values()


def test_miniapp_orders_rejects_missing_telegram_authorization(monkeypatch):
    monkeypatch.setattr(
        telegram_account, "get_settings",
        lambda: SimpleNamespace(bot_token=SecretStr("123:demo-token")),
    )
    with pytest.raises(HTTPException) as error:
        asyncio.run(telegram_account.miniapp_orders(Response(), ""))
    assert error.value.status_code == 401
