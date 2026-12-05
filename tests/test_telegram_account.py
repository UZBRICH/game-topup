import hashlib
import hmac
import json
from urllib.parse import urlencode

import pytest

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
    check_string = "\\n".join(f"{key}={value}" for key, value in sorted(values.items()))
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
