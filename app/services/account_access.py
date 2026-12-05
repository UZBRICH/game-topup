"""Verified account and operator access helpers."""
from __future__ import annotations

from fastapi import HTTPException, Request
from sqlalchemy import select

from app.config import get_settings
from app.database import SessionLocal
from app.models.entities import AdminUser, User
from app.models.telegram_identity import TelegramIdentity
from app.services.telegram_login import read_session_token


def _phone_digits(value: str | None) -> str:
    return "".join(char for char in (value or "") if char.isdigit())


async def account_from_request(request: Request, session):
    settings = get_settings()
    user_id = read_session_token(request.cookies.get(settings.session_cookie_name, ""))
    if user_id is None:
        return None
    user = await session.get(User, user_id)
    if user is None:
        return None
    result = await session.execute(select(TelegramIdentity).where(TelegramIdentity.user_id == user_id))
    identity = result.scalar_one_or_none()
    if identity is None or identity.phone_verified_at is None:
        return None
    return user, identity


async def ensure_operator(session, user: User, identity: TelegramIdentity):
    """Promote only the account matching both configured, verified owner identifiers."""
    settings = get_settings()
    expected_phone = _phone_digits(settings.admin_phone_number)
    expected_username = (settings.admin_telegram_username or "").strip().lstrip("@").casefold()
    if not expected_phone or not expected_username:
        return None
    if _phone_digits(identity.phone_number) != expected_phone:
        return None
    if (identity.telegram_username or "").strip().lstrip("@").casefold() != expected_username:
        return None
    result = await session.execute(select(AdminUser).where(AdminUser.user_id == user.id))
    admin = result.scalar_one_or_none()
    if admin is None:
        admin = AdminUser(user_id=user.id, role="operator")
        session.add(admin)
        await session.flush()
    elif admin.role != "operator":
        admin.role = "operator"
        await session.flush()
    return admin


async def optional_account(request: Request) -> dict | None:
    """Return a verified signed-in account when present; guests remain supported."""
    async with SessionLocal() as session:
        account = await account_from_request(request, session)
        if account is None:
            return None
        user, identity = account
        return {"user_id": user.id, "phone_number": identity.phone_number}


async def require_account(request: Request) -> dict:
    account = await optional_account(request)
    if account is None:
        raise HTTPException(status_code=401, detail="Sign in with your verified Telegram account")
    return account


async def require_operator(request: Request) -> dict:
    async with SessionLocal() as session:
        account = await account_from_request(request, session)
        if account is None:
            raise HTTPException(status_code=401, detail="Sign in with your verified Telegram account")
        user, identity = account
        admin = await ensure_operator(session, user, identity)
        if admin is None:
            result = await session.execute(select(AdminUser).where(AdminUser.user_id == user.id))
            admin = result.scalar_one_or_none()
        if admin is None or admin.role != "operator":
            raise HTTPException(status_code=403, detail="Operator access required")
        await session.commit()
        return {"user_id": user.id, "admin_user_id": admin.id, "role": admin.role}
