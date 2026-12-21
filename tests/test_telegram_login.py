import uuid

from app.config import get_settings
from app.services.telegram_login import (
    challenge_key,
    code_digest,
    create_session_token,
    read_session_token,
)


def test_challenge_key_does_not_expose_the_raw_token():
    token = "a" * 32
    key = challenge_key(token)
    assert token not in key
    assert key.startswith("game-topup:telegram-login:")


def test_code_digest_is_bound_to_the_challenge():
    assert code_digest("challenge-one", "123456") == code_digest("challenge-one", "123456")
    assert code_digest("challenge-one", "123456") != code_digest("challenge-two", "123456")
    assert code_digest("challenge-one", "123456") != code_digest("challenge-one", "654321")


def test_signed_session_token_round_trips():
    user_id = uuid.uuid4()
    token = create_session_token(user_id, now=1_700_000_000)
    assert read_session_token(token, now=1_700_000_001) == user_id


def test_expired_or_tampered_session_token_is_rejected():
    user_id = uuid.uuid4()
    token = create_session_token(user_id, now=1_700_000_000)
    assert read_session_token(token, now=1_700_100_000) is None
    assert read_session_token(token[:-1] + ("0" if token[-1] != "0" else "1"), now=1_700_000_001) is None


def test_session_token_expires_at_the_exact_boundary():
    user_id = uuid.uuid4()
    issued_at = 1_700_000_000
    token = create_session_token(user_id, now=issued_at)
    expires_at = issued_at + get_settings().session_ttl_seconds
    assert read_session_token(token, now=expires_at - 1) == user_id
    assert read_session_token(token, now=expires_at) is None


def test_malformed_session_tokens_are_rejected():
    for token in (
        "",
        "not-a-session",
        "not-a-uuid.1700000000.signature",
        f"{uuid.uuid4()}.not-a-timestamp.signature",
        f"{uuid.uuid4()}.1700000000.",
        f"{uuid.uuid4()}.1700000000.signature.extra",
    ):
        assert read_session_token(token, now=1_700_000_001) is None
