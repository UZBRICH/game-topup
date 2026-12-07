"""Telegram Mini App account endpoint; only accepts Telegram-signed initData."""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl

from fastapi import APIRouter, Header, HTTPException, Response
from sqlalchemy import desc, select

from app.config import get_settings
from app.database import SessionLocal
from app.models.entities import DemoOrder, User
from app.models.telegram_identity import TelegramIdentity
from app.services.orders.demo_timeline import load_demo_order_timelines

router = APIRouter(prefix="/api/miniapp", tags=["telegram-account"])


def validate_init_data(init_data: str, bot_token: str, *, now: int | None = None) -> dict:
    if not init_data or len(init_data) > 8192:
        raise ValueError("Missing or oversized Telegram initData")
    pairs = parse_qsl(init_data, keep_blank_values=True, strict_parsing=True)
    values = dict(pairs)
    if len(values) != len(pairs) or "hash" not in values or "auth_date" not in values or "user" not in values:
        raise ValueError("Malformed Telegram initData")
    supplied_hash = values.pop("hash")
    check_string = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    expected_hash = hmac.new(secret_key, check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_hash, supplied_hash):
        raise ValueError("Invalid Telegram initData signature")
    try:
        auth_date = int(values["auth_date"])
        telegram_user = json.loads(values["user"])
        telegram_user_id = int(telegram_user["id"])
    except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid Telegram user data") from exc
    current_time = int(time.time()) if now is None else now
    if auth_date > current_time + 60 or current_time - auth_date > 86400:
        raise ValueError("Expired Telegram initData")
    if telegram_user_id <= 0:
        raise ValueError("Invalid Telegram user ID")
    return {"telegram_user_id": telegram_user_id, "first_name": str(telegram_user.get("first_name", ""))[:120], "username": str(telegram_user.get("username", ""))[:64]}


def _validated_telegram_identity(authorization: str) -> dict:
    configured_token = get_settings().bot_token
    token = configured_token.get_secret_value().strip() if configured_token else ""
    if not token:
        raise HTTPException(status_code=503, detail="Telegram account login is not configured")
    if not authorization.startswith("tma "):
        raise HTTPException(status_code=401, detail="Telegram Mini App authorization required")
    try:
        return validate_init_data(authorization[4:], token)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid or expired Telegram login") from None


@router.get("/account")
async def miniapp_account(response: Response, authorization: str = Header(default="")) -> dict:
    response.headers["Cache-Control"] = "private, no-store"
    identity = _validated_telegram_identity(authorization)

    async with SessionLocal() as session:
        result = await session.execute(
            select(TelegramIdentity).where(
                TelegramIdentity.telegram_user_id == identity["telegram_user_id"]
            )
        )
        linked = result.scalar_one_or_none()
        if linked is None:
            return {
                "registered": False,
                "phone_verified": False,
                "message": "Share your own phone number with the Game Top-Up bot to finish registration.",
            }
        linked.telegram_username = identity["username"] or linked.telegram_username
        await session.commit()
        user = await session.get(User, linked.user_id)
        if user is None or linked.phone_verified_at is None:
            return {
                "registered": False,
                "phone_verified": False,
                "message": "Your Telegram identity is not linked to an active verified account.",
            }
        return {
            "registered": True,
            "phone_verified": True,
            "account_id": str(user.id),
            "first_name": identity["first_name"],
            "demo_wallet": {
                "balance_uzs": 50000,
                "spendable": False,
                "label": "Illustrative demo credit — not real money",
            },
        }


@router.get("/orders")
async def miniapp_orders(response: Response, authorization: str = Header(default="")) -> dict:
    """Return only demo orders belonging to the verified Telegram account."""
    response.headers["Cache-Control"] = "private, no-store"
    identity = _validated_telegram_identity(authorization)

    async with SessionLocal() as session:
        result = await session.execute(
            select(TelegramIdentity).where(
                TelegramIdentity.telegram_user_id == identity["telegram_user_id"]
            )
        )
        linked = result.scalar_one_or_none()
        if linked is None or linked.phone_verified_at is None:
            return {"registered": False, "orders": []}

        user = await session.get(User, linked.user_id)
        if user is None:
            return {"registered": False, "orders": []}

        result = await session.execute(
            select(DemoOrder)
            .where(DemoOrder.user_id == user.id)
            .order_by(desc(DemoOrder.created_at))
            .limit(50)
        )
        orders = result.scalars().all()
        timelines = await load_demo_order_timelines(session, orders)
        return {
            "registered": True,
            "orders": [
                {
                    "order_number": order.order_number,
                    "game": order.game_name,
                    "package": order.package_name,
                    "total_uzs": order.total_uzs,
                    "status": order.status,
                    "created_at": order.created_at.isoformat(),
                    "timeline": timelines.get(str(order.id), []),
                    "demo": True,
                }
                for order in orders
            ],
        }


async def require_miniapp_account(authorization: str = Header(default="")) -> dict:
    """Resolve a verified user account from Telegram-signed Mini App initData."""
    identity = _validated_telegram_identity(authorization)
    async with SessionLocal() as session:
        result = await session.execute(
            select(TelegramIdentity).where(
                TelegramIdentity.telegram_user_id == identity["telegram_user_id"]
            )
        )
        linked = result.scalar_one_or_none()
        if linked is None or linked.phone_verified_at is None:
            raise HTTPException(status_code=401, detail="Verified Telegram account required")
        user = await session.get(User, linked.user_id)
        if user is None:
            raise HTTPException(status_code=401, detail="Verified Telegram account required")
        return {"user_id": user.id, "phone_number": linked.phone_number}
