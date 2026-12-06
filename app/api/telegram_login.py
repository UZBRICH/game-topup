"""Telegram-delivered one-time codes for website sign-in."""
from __future__ import annotations

import json
import secrets
import time
import uuid
from typing import Literal

from aiogram import Bot
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.config import get_settings
from app.database import SessionLocal
from app.models.entities import User
from app.models.telegram_identity import TelegramIdentity
from app.services.account_access import ensure_operator
from app.services.telegram_login import (
    challenge_key,
    code_digest,
    create_session_token,
    login_redis,
    read_session_token,
)

router = APIRouter(prefix="/api/auth", tags=["telegram-login"])
CHALLENGE_TTL_SECONDS = 300
MAX_CODE_ATTEMPTS = 5


class VerifyTelegramCode(BaseModel):
    challenge: str = Field(min_length=24, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    code: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")
    language: Literal["uz", "ru", "en"] = "uz"


@router.post("/telegram/start")
async def start_telegram_login(request: Request) -> dict:
    settings = get_settings()
    token = settings.bot_token.get_secret_value().strip() if settings.bot_token else ""
    if not token:
        raise HTTPException(status_code=503, detail="Telegram sign-in is not configured")

    redis = login_redis()
    client_host = request.client.host if request.client else "unknown"
    rate_key = f"game-topup:telegram-login-start:{client_host}"
    try:
        allowed = await redis.set(rate_key, "1", ex=10, nx=True)
        if not allowed:
            raise HTTPException(status_code=429, detail="Please wait before requesting another code")

        bot = Bot(token=token)
        try:
            bot_user = await bot.get_me()
        except Exception:
            raise HTTPException(status_code=503, detail="Telegram bot is temporarily unavailable") from None
        finally:
            await bot.session.close()
        if not bot_user.username:
            raise HTTPException(status_code=503, detail="Telegram bot username is unavailable")

        challenge = secrets.token_urlsafe(24)
        await redis.set(
            challenge_key(challenge),
            json.dumps({"created_at": int(time.time()), "attempts": 0}),
            ex=CHALLENGE_TTL_SECONDS,
        )
        return {
            "challenge": challenge,
            "bot_url": f"https://t.me/{bot_user.username}?start=web_{challenge}",
            "expires_in": CHALLENGE_TTL_SECONDS,
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail="Telegram sign-in is temporarily unavailable") from None
    finally:
        await redis.aclose()


@router.post("/telegram/verify")
async def verify_telegram_login(payload: VerifyTelegramCode, response: Response) -> dict:
    redis = login_redis()
    key = challenge_key(payload.challenge)
    attempts_key = key + ":attempts"
    try:
        raw = await redis.get(key)
        if raw is None:
            raise HTTPException(status_code=400, detail="This sign-in request has expired")
        challenge_data = json.loads(raw)
        stored_digest = challenge_data.get("code_hash")
        telegram_user_id = challenge_data.get("telegram_user_id")
        if not stored_digest or not telegram_user_id:
            raise HTTPException(status_code=409, detail="Open the Telegram bot link and request your code first")
        if not secrets.compare_digest(stored_digest, code_digest(payload.challenge, payload.code)):
            attempts = await redis.incr(attempts_key)
            if attempts == 1:
                await redis.expire(attempts_key, CHALLENGE_TTL_SECONDS)
            if attempts >= MAX_CODE_ATTEMPTS:
                await redis.delete(key, attempts_key)
                raise HTTPException(status_code=429, detail="Too many incorrect codes. Start again.")
            raise HTTPException(status_code=400, detail="The code is incorrect")
        consumed = await redis.getdel(key)
        if consumed is None or consumed != raw:
            raise HTTPException(status_code=409, detail="This sign-in code has already been used")
        await redis.delete(attempts_key)
        user_id = uuid.UUID(str(challenge_data["user_id"]))
        async with SessionLocal() as session:
            identity_result = await session.execute(
                select(TelegramIdentity).where(
                    TelegramIdentity.telegram_user_id == int(telegram_user_id),
                    TelegramIdentity.user_id == user_id,
                )
            )
            identity = identity_result.scalar_one_or_none()
            user = await session.get(User, user_id)
            if identity is None or user is None or identity.phone_verified_at is None:
                raise HTTPException(status_code=403, detail="This Telegram account is not registered")
            await ensure_operator(session, user, identity)
            await session.commit()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail="Telegram sign-in is temporarily unavailable") from None
    finally:
        await redis.aclose()

    settings = get_settings()
    response.set_cookie(
        key=settings.session_cookie_name,
        value=create_session_token(user_id),
        max_age=settings.session_ttl_seconds,
        httponly=True,
        secure=settings.cookie_secure or settings.app_env == "production",
        samesite="lax",
        path="/",
    )
    return {"authenticated": True, "redirect_url": f"/{payload.language}/account"}


@router.get("/me")
async def current_account(request: Request) -> dict:
    settings = get_settings()
    raw_token = request.cookies.get(settings.session_cookie_name, "")
    user_id = read_session_token(raw_token)
    if user_id is None:
        return {"authenticated": False}
    async with SessionLocal() as session:
        user = await session.get(User, user_id)
        if user is None:
            return {"authenticated": False}
        result = await session.execute(
            select(TelegramIdentity).where(TelegramIdentity.user_id == user_id)
        )
        identity = result.scalar_one_or_none()
        if identity is None or identity.phone_verified_at is None:
            return {"authenticated": False}
        admin = await ensure_operator(session, user, identity)
        if admin is None:
            from app.models.entities import AdminUser
            admin_result = await session.execute(select(AdminUser).where(AdminUser.user_id == user_id))
            admin = admin_result.scalar_one_or_none()
        await session.commit()
        return {
            "authenticated": True,
            "account_id": str(user.id),
            "telegram_linked": True,
            "phone_verified": True,
            "phone_number": identity.phone_number,
            "telegram_username": identity.telegram_username,
            "role": admin.role if admin and admin.role == "operator" else "customer",
            "preferred_language": user.preferred_language,
            "member_since": user.created_at.isoformat(),
            "email": user.email,
        }


@router.post("/logout")
async def logout(response: Response) -> dict:
    settings = get_settings()
    response.delete_cookie(
        key=settings.session_cookie_name,
        path="/",
        secure=settings.cookie_secure or settings.app_env == "production",
        httponly=True,
        samesite="lax",
    )
    return {"authenticated": False}
