import uuid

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
