"""Preview-only order creation and tracking endpoints.

These endpoints persist a demo request for testing the storefront. They never initiate
Click/Payme payments, debit a wallet, contact a supplier, or perform a real top-up.
"""

from __future__ import annotations

import secrets
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from app.database import SessionLocal
from app.models.entities import DemoOrder
from app.telegram.demo_catalog import GAMES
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
    payment_method: Literal["click", "payme"]
    promo_code: str | None = Field(default=None, max_length=60)
    language: Literal["uz", "ru", "en"] = "uz"


class DemoTrackRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_number: str = Field(min_length=4, max_length=24)
    contact: str = Field(min_length=3, max_length=320)


_MESSAGES = {
    "uz": "Demo buyurtma saqlandi. Bu haqiqiy to‘lov yoki o‘yin hisobini to‘ldirish emas.",
    "ru": "Демо-заказ сохранён. Это не реальная оплата и не пополнение игрового аккаунта.",
    "en": "Demo order saved. No real payment or game-account top-up was made.",
}


@router.post("/orders", status_code=201)
async def create_demo_order(payload: DemoOrderRequest) -> dict:
    game = GAMES_BY_SLUG.get(payload.game)
    catalog_game = GAMES.get(payload.game)
    if game is None or catalog_game is None:
        raise HTTPException(status_code=404, detail="Unknown game")

    package = next(
        (item for item in catalog_game["packages"] if item[0] == payload.package_id),
        None,
    )
    if package is None:
        raise HTTPException(status_code=404, detail="Package is not available")

    expected_fields = {field.name: field for field in game.fields}
    if set(payload.account) != set(expected_fields):
        raise HTTPException(status_code=422, detail="Game account fields do not match")
    account: dict[str, str] = {}
    for name, field in expected_fields.items():
        value = payload.account[name].strip()
        if not value or len(value) > field.max_length:
            raise HTTPException(status_code=422, detail=f"Invalid {name}")
        account[name] = value

    phone = (payload.contact.phone or "").strip() or None
    email = (payload.contact.email or "").strip().lower() or None
    if not phone and not email:
        raise HTTPException(status_code=422, detail="A phone number or email is required")
    if email and ("@" not in email or "." not in email.rsplit("@", 1)[-1]):
        raise HTTPException(status_code=422, detail="Invalid email address")
    if payload.promo_code:
        raise HTTPException(status_code=422, detail="Promo codes are not enabled in demo mode")

    _, package_name, price_uzs = package
    order_number = f"GT-{secrets.token_hex(6).upper()}"
    order = DemoOrder(
        order_number=order_number,
        game_slug=game.slug,
        game_name=game.name,
        package_id=payload.package_id,
        package_name=package_name,
        account_data=account,
        contact_phone=phone,
        contact_email=email,
        payment_method=payload.payment_method,
        total_uzs=price_uzs,
        status="demo_created",
        language=payload.language,
    )

    async with SessionLocal() as session:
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
async def track_demo_order(payload: DemoTrackRequest) -> dict:
    supplied_contact = payload.contact.strip()
    normalized_email = supplied_contact.lower()
    async with SessionLocal() as session:
        result = await session.execute(
            select(DemoOrder).where(
                DemoOrder.order_number == payload.order_number.strip().upper()
            )
        )
        order = result.scalar_one_or_none()

    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    phone_matches = bool(order.contact_phone) and secrets.compare_digest(
        supplied_contact, order.contact_phone
    )
    email_matches = bool(order.contact_email) and secrets.compare_digest(
        normalized_email, order.contact_email
    )
    if not (phone_matches or email_matches):
        raise HTTPException(status_code=404, detail="Order not found")

    return {
        "order_number": order.order_number,
        "status": order.status,
        "game": order.game_name,
        "package": order.package_name,
        "total_uzs": order.total_uzs,
        "payment_status": "not_processed",
        "updated_at": order.created_at.isoformat(),
        "demo": True,
    }
