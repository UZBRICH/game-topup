"""Preview-only order creation and tracking endpoints.

These endpoints persist a demo request for testing the storefront. They never initiate
Click/Payme payments, debit a wallet, contact a supplier, or perform a real top-up.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import secrets
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, or_, select

from app.database import SessionLocal
from app.models.entities import DemoOrder
from app.services.account_access import optional_account
from app.services.demo_order_rate_limit import enforce_demo_order_rate_limit
from app.telegram.demo_catalog import GAMES
from app.web import catalog
from app.web.games import GAMES_BY_SLUG

router = APIRouter(prefix="/api/demo", tags=["demo-orders"])


class DemoContact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    phone: str | None = Field(default=None, max_length=32)
    email: str | None = Field(default=None, max_length=320)


class DemoOrderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    game: str = Field(min_length=1, max_length=80)
    package_id: str = Field(min_length=1, max_length=100)
    account: dict[str, str]
    contact: DemoContact
    payment_method: Literal["click", "payme", "demo"]
    promo_code: str | None = Field(default=None, max_length=60)
    language: Literal["uz", "ru", "en"] = "uz"


_MESSAGES = {
    "uz": "Demo buyurtma saqlandi. Bu haqiqiy to‘lov yoki o‘yin hisobini to‘ldirish emas.",
    "ru": "Демо-заказ сохранён. Это не реальная оплата и не пополнение игрового аккаунта.",
    "en": "Demo order saved. No real payment or game-account top-up was made.",
}


@router.get("/catalog")
async def demo_catalog(response: Response) -> dict:
    """Return the shared demo catalogue with current operator-managed sample prices."""
    response.headers["Cache-Control"] = "no-store"
    games = []
    for slug, item in GAMES.items():
        packages = await catalog.list_packages(slug)
        games.append({
            "slug": slug,
            "name": item["name"],
            "emoji": item["emoji"],
            "cover": item.get("cover"),
            "packages": [
                {"id": package.id, "name": package.name, "price_uzs": package.price_uzs}
                for package in packages
            ],
        })
    return {"games": games, "demo": True}


@router.post("/orders", status_code=201)
async def create_demo_order(
    payload: DemoOrderRequest,
    signed_in_account: dict | None = Depends(optional_account),
) -> dict:
    game = GAMES_BY_SLUG.get(payload.game)
    if game is None:
        raise HTTPException(status_code=404, detail="Unknown game")

    packages = await catalog.list_packages(payload.game)
    package = next((item for item in packages if item.id == payload.package_id), None)
    if package is None:
        raise HTTPException(status_code=404, detail="Package is not available")

    expected_fields = {field.name: field for field in game.fields}
    if set(payload.account) != set(expected_fields):
        raise HTTPException(status_code=422, detail="Game account fields do not match")
    game_account: dict[str, str] = {}
    for name, field in expected_fields.items():
        value = payload.account[name].strip()
        if not value or len(value) > field.max_length:
            raise HTTPException(status_code=422, detail=f"Invalid {name}")
        game_account[name] = value

    phone = (payload.contact.phone or "").strip() or None
    phone_digits = "".join(character for character in (phone or "") if character.isdigit())
    email = (payload.contact.email or "").strip().lower() or None
    if phone and not 7 <= len(phone_digits) <= 15:
        raise HTTPException(status_code=422, detail="Invalid phone number")
    if not phone and signed_in_account:
        phone = signed_in_account["phone_number"]
    if not phone and not email:
        raise HTTPException(status_code=422, detail="A phone number or email is required")
    if email and ("@" not in email or "." not in email.rsplit("@", 1)[-1]):
        raise HTTPException(status_code=422, detail="Invalid email address")
    if payload.promo_code:
        raise HTTPException(status_code=422, detail="Promo codes are not enabled in demo mode")

    if signed_in_account:
        await enforce_demo_order_rate_limit(
            f"user:{signed_in_account['user_id']}",
            limit=5,
            window_seconds=15 * 60,
        )
    else:
        # Enforce the guest limit against every supplied contact method. Otherwise,
        # rotating one field while keeping the other would bypass the shared limit.
        if phone:
            # Ignore spaces, punctuation, and formatting differences so the same
            # phone number always maps to the same shared rate-limit identity.
            await enforce_demo_order_rate_limit(
                f"phone:{phone_digits}",
                limit=3,
                window_seconds=15 * 60,
            )
        if email:
            await enforce_demo_order_rate_limit(
                f"email:{email}",
                limit=3,
                window_seconds=15 * 60,
            )
    package_name, price_uzs = package.name, package.price_uzs
    order_number = f"GT-{secrets.token_hex(6).upper()}"
    order = DemoOrder(
        user_id=signed_in_account["user_id"] if signed_in_account else None,
        order_number=order_number,
        game_slug=game.slug,
        game_name=game.name,
        package_id=payload.package_id,
        package_name=package_name,
        account_data=game_account,
        contact_phone=phone,
        contact_email=email,
        payment_method=payload.payment_method,
        total_uzs=price_uzs,
        status="demo_created",
        language=payload.language,
    )

    async with SessionLocal() as session:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=15)
        if signed_in_account:
            recent_filters = [
                DemoOrder.user_id == signed_in_account["user_id"],
                DemoOrder.created_at >= cutoff,
            ]
            order_limit = 5
        else:
            contact_filters = []
            if phone:
                contact_filters.append(DemoOrder.contact_phone == phone)
            if email:
                contact_filters.append(DemoOrder.contact_email == email)
            recent_filters = [
                DemoOrder.user_id.is_(None),
                DemoOrder.created_at >= cutoff,
                or_(*contact_filters),
            ]
            order_limit = 3

        recent_count = await session.scalar(
            select(func.count(DemoOrder.id)).where(*recent_filters)
        ) or 0
        if recent_count >= order_limit:
            raise HTTPException(
                status_code=429,
                detail="Too many demo orders. Please wait before trying again.",
            )

        session.add(order)
        await session.commit()
        await session.refresh(order)

    return {
        "order_number": order.order_number,
        "status": order.status,
        "game": order.game_name,
        "package": order.package_name,
        "total_uzs": order.total_uzs,
        "payment_status": "not_processed",
        "message": _MESSAGES[payload.language],
        "created_at": order.created_at.isoformat(),
        "demo": True,
    }


@router.post("/orders/track")
async def track_demo_order() -> dict:
    """Shared order-number/contact lookup is retired; use the private account history."""
    raise HTTPException(
        status_code=410,
        detail="Order lookup by shared contact details is disabled. Sign in to view your own orders.",
    )
