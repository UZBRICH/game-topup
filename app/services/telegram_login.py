"""Short-lived Telegram website login challenges and signed browser sessions."""
from __future__ import annotations

import hashlib
import hmac
import time
import uuid

from redis.asyncio import Redis

from app.config import get_settings


def login_redis() -> Redis:
    return Redis.from_url(get_settings().redis_url, decode_responses=True)


def challenge_key(token: str) -> str:
    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    return f"game-topup:telegram-login:{digest}"


def code_digest(token: str, code: str) -> str:
    secret = get_settings().app_secret_key.get_secret_value().encode("utf-8")
    return hmac.new(secret, f"{token}:{code}".encode("utf-8"), hashlib.sha256).hexdigest()


def create_session_token(user_id: uuid.UUID, *, now: int | None = None) -> str:
    settings = get_settings()
    expires_at = (int(time.time()) if now is None else now) + settings.session_ttl_seconds
    payload = f"{user_id}.{expires_at}"
    secret = settings.app_secret_key.get_secret_value().encode("utf-8")
    signature = hmac.new(secret, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{signature}"


def read_session_token(value: str, *, now: int | None = None) -> uuid.UUID | None:
    try:
        user_id, expires_text, supplied_signature = value.split(".", 2)
        expires_at = int(expires_text)
        parsed_user_id = uuid.UUID(user_id)
    except (AttributeError, TypeError, ValueError):
        return None
    settings = get_settings()
    payload = f"{user_id}.{expires_at}"
    secret = settings.app_secret_key.get_secret_value().encode("utf-8")
    expected = hmac.new(secret, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    current_time = int(time.time()) if now is None else now
    if expires_at <= current_time or not hmac.compare_digest(expected, supplied_signature):
        return None
    return parsed_user_id
