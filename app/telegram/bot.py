"""Aiogram bot for the demo storefront and phone-verified account registration."""
from __future__ import annotations

import json
import logging
import secrets
import uuid
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.filters.command import CommandObject
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton,
    Message, ReplyKeyboardMarkup, ReplyKeyboardRemove, WebAppInfo,
)
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError

from app.config import get_settings
from app.database import SessionLocal
from app.models.entities import User
from app.models.telegram_identity import TelegramIdentity
from app.telegram.demo_catalog import GAMES, TEXT
from app.web import catalog
from app.services.telegram_login import challenge_key, code_digest, login_redis

logger = logging.getLogger(__name__)
router = Router(name="game-topup-preview")


def _games_keyboard(lang: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"{item['emoji']} {item['name']}", callback_data=f"game:{lang}:{slug}")]
        for slug, item in GAMES.items()
    ]
    mini_app_url = (get_settings().mini_app_url or "").strip()
    if mini_app_url.startswith("https://"):
        rows.append([InlineKeyboardButton(text=TEXT[lang]["open"], web_app=WebAppInfo(url=mini_app_url))])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _mini_app_reply_keyboard(lang: str):
    """Keep a persistent Mini App launcher in the chat keyboard after registration."""
    mini_app_url = (get_settings().mini_app_url or "").strip()
    if not mini_app_url.startswith("https://"):
        return ReplyKeyboardRemove()
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=TEXT[lang]["open"], web_app=WebAppInfo(url=mini_app_url))]],
        resize_keyboard=True,
        is_persistent=True,
    )


def _contact_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Share my phone number / Telefon raqamimni ulashish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


async def _registered_language(telegram_user_id: int) -> str | None:
    """Return the saved language only when this Telegram user is already linked."""
    async with SessionLocal() as session:
        result = await session.execute(
            select(TelegramIdentity).where(TelegramIdentity.telegram_user_id == telegram_user_id)
        )
        identity = result.scalars().first()
        if identity is None:
            return None
        user = await session.get(User, identity.user_id)
        if user is None:
            return None
        return user.preferred_language if user.preferred_language in TEXT else "uz"


async def _save_language(telegram_user_id: int, lang: str) -> None:
    async with SessionLocal() as session:
        result = await session.execute(
            select(TelegramIdentity).where(TelegramIdentity.telegram_user_id == telegram_user_id)
        )
        identity = result.scalars().first()
        if identity is None:
            return
        user = await session.get(User, identity.user_id)
        if user is not None:
            user.preferred_language = lang
            await session.commit()


async def _claim_login_challenge(redis, key: str, telegram_user_id: int, ttl: int) -> bool:
    """Atomically allow only one Telegram account to claim a browser login challenge."""
    claimed = await redis.set(
        key + ":claimed",
        str(telegram_user_id),
        ex=ttl,
        nx=True,
    )
    return bool(claimed)

def _language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇺🇿 Oʻzbekcha", callback_data="lang:uz"),
         InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
         InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en")]
    ])



@router.message(CommandStart(deep_link=True))
async def telegram_website_login(message: Message, command: CommandObject) -> None:
    """Issue a short-lived website login code only to an already verified Telegram account."""
    args = command.args or ""
    if not args.startswith("web_"):
        await message.answer("This sign-in link is not valid. Open the website and request a new one.")
        return
    challenge = args[4:]
    sender = message.from_user
    if sender is None:
        await message.answer("I could not identify your Telegram account. Please try again.")
        return

    redis = login_redis()
    key = challenge_key(challenge)
    try:
        raw = await redis.get(key)
        if raw is None:
            await message.answer("This sign-in link has expired. Return to the website and request a new code.")
            return
        data = json.loads(raw)
        if data.get("telegram_user_id") is not None:
            await message.answer(
                "This sign-in link has already been used. Return to the website and request a new one."
            )
            return
        async with SessionLocal() as session:
            result = await session.execute(
                select(TelegramIdentity).where(
                    TelegramIdentity.telegram_user_id == sender.id
                )
            )
            identity = result.scalar_one_or_none()
            if identity is None or identity.phone_verified_at is None:
                await message.answer(
                    "Your Game Top-Up account is not registered yet. Use /start without a link "
                    "and verify your own phone number first."
                )
                return
            identity.telegram_username = (getattr(sender, "username", None) or "").lstrip("@")[:64] or None
            await session.commit()
            user = await session.get(User, identity.user_id)
            if user is None:
                await message.answer("Your account could not be found. Please contact support.")
                return

        ttl = await redis.ttl(key)
        if ttl <= 0:
            await message.answer("This sign-in link has expired. Return to the website and request a new code.")
            return
        if not await _claim_login_challenge(redis, key, sender.id, ttl):
            await message.answer(
                "This sign-in link has already been used. Return to the website and request a new one."
            )
            return

        code = f"{secrets.randbelow(1_000_000):06d}"
        data.update({
            "telegram_user_id": sender.id,
            "user_id": str(identity.user_id),
            "code_hash": code_digest(challenge, code),
            "attempts": 0,
        })
        await redis.set(key, json.dumps(data), ex=ttl)
        await redis.delete(key + ":attempts")
        await message.answer(
            f"🔐 Your Game Top-Up website sign-in code is: {code}\n\n"
            "Enter this 6-digit code on the website. It expires in 5 minutes and can only be used once. "
            "Do not share it with anyone."
        )
    except Exception as exc:
        logger.error("Telegram website login code issue failed (%s).", type(exc).__name__)
        await message.answer("I could not create a sign-in code right now. Please request a new one.")
    finally:
        await redis.aclose()


@router.message(CommandStart())
async def start(message: Message) -> None:
    sender = message.from_user
    if sender is not None:
        try:
            lang = await _registered_language(sender.id)
        except Exception as exc:
            logger.error("Telegram account lookup failed (%s).", type(exc).__name__)
            await message.answer(
                "⚠️ I could not check your account right now. Please try /start again.",
                reply_markup=ReplyKeyboardRemove(),
            )
            return
        if lang:
            await message.answer(TEXT[lang]["welcome"], reply_markup=_games_keyboard(lang))
            await message.answer(
                "📱 Open the Game Top-Up Mini App using the button below.",
                reply_markup=_mini_app_reply_keyboard(lang),
            )
            return

    await message.answer(
        "Welcome to Game Top-Up! To create your demo account, share your own phone number using the button below.\n"
        "Game Top-Up akkauntini yaratish uchun pastdagi tugma orqali o‘z telefon raqamingizni ulashing.",
        reply_markup=_contact_keyboard(),
    )


@router.message(F.contact)
async def verify_contact(message: Message) -> None:
    """Verify a user's own contact and replace the contact keyboard after success."""
    contact = message.contact
    sender = message.from_user
    if sender is None or contact is None or contact.user_id != sender.id:
        await message.answer(
            "Please use the button to share your own Telegram phone number. Boshqa odamning raqami qabul qilinmaydi.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return

    phone = contact.phone_number.strip()
    if not phone:
        await message.answer(
            "Telegram did not provide a phone number. Please share your contact again.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return

    status_message = await message.answer("📱 Contact received. Verifying your account...")
    now = datetime.now(timezone.utc)
    conflict = False

    try:
        async with SessionLocal() as session:
            result = await session.execute(
                select(TelegramIdentity).where(
                    or_(
                        TelegramIdentity.telegram_user_id == sender.id,
                        TelegramIdentity.phone_number == phone,
                    )
                )
            )
            matches = result.scalars().all()
            identity = next((item for item in matches if item.telegram_user_id == sender.id), None)
            phone_owner = next((item for item in matches if item.phone_number == phone), None)

            if phone_owner is not None and phone_owner.telegram_user_id != sender.id:
                conflict = True
            elif identity is None:
                user = User(id=uuid.uuid4(), preferred_language="uz")
                session.add(user)
                session.add(
                    TelegramIdentity(
                        user_id=user.id,
                        telegram_user_id=sender.id,
                        phone_number=phone,
                        telegram_username=(getattr(sender, "username", None) or "").lstrip("@")[:64] or None,
                        phone_verified_at=now,
                    )
                )
            else:
                identity.phone_number = phone
                identity.telegram_username = (getattr(sender, "username", None) or "").lstrip("@")[:64] or None
                identity.phone_verified_at = now

            if not conflict:
                try:
                    await session.commit()
                except IntegrityError:
                    await session.rollback()
                    retry = await session.execute(
                        select(TelegramIdentity).where(
                            or_(
                                TelegramIdentity.telegram_user_id == sender.id,
                                TelegramIdentity.phone_number == phone,
                            )
                        )
                    )
                    retry_matches = retry.scalars().all()
                    retry_identity = next(
                        (item for item in retry_matches if item.telegram_user_id == sender.id),
                        None,
                    )
                    retry_phone_owner = next(
                        (item for item in retry_matches if item.phone_number == phone),
                        None,
                    )
                    if retry_phone_owner is not None and retry_phone_owner.telegram_user_id != sender.id:
                        conflict = True
                    elif retry_identity is not None and retry_identity.phone_number == phone:
                        conflict = False
                    else:
                        raise
    except Exception as exc:
        logger.error("Telegram contact verification failed (%s).", type(exc).__name__)
        await status_message.edit_text(
            "⚠️ I could not verify your contact right now. Please try sharing it again in a moment."
        )
        return

    if conflict:
        await status_message.edit_text(
            "This phone number is already linked to another account. Please contact support."
        )
        return

    await status_message.edit_text(
        "✅ Your demo account is verified!\n🌐 Choose your language / Tilni tanlang / Выберите язык:",
        reply_markup=_language_keyboard(),
    )
    # ReplyKeyboardMarkup is persistent: explicitly replace the old request_contact
    # keyboard with a Mini App launcher (or remove it when no HTTPS URL is configured).
    await message.answer(
        "📱 Your Mini App button is ready below.",
        reply_markup=_mini_app_reply_keyboard("uz"),
    )


@router.callback_query(F.data.startswith("lang:"))
async def choose_language(callback: CallbackQuery) -> None:
    lang = callback.data.split(":")[1]
    if lang not in TEXT:
        await callback.answer("Unknown language", show_alert=True)
        return
    if callback.from_user is not None:
        try:
            await _save_language(callback.from_user.id, lang)
        except Exception as exc:
            logger.error("Telegram language preference update failed (%s).", type(exc).__name__)
    await callback.message.edit_text(TEXT[lang]["welcome"], reply_markup=_games_keyboard(lang))
    await callback.message.answer(
        "📱 " + TEXT[lang]["open"],
        reply_markup=_mini_app_reply_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("game:"))
async def choose_game(callback: CallbackQuery) -> None:
    _, lang, slug = callback.data.split(":", 2)
    game = GAMES.get(slug)
    if lang not in TEXT or game is None:
        await callback.answer("Unavailable", show_alert=True)
        return
    packages = await catalog.list_packages(slug)
    rows = [
        [InlineKeyboardButton(
            text=f"{package.name} — {package.price_uzs:,} UZS (DEMO)",
            callback_data=f"pack:{lang}:{slug}:{package.id}",
        )]
        for package in packages
    ]
    rows.append([InlineKeyboardButton(text=TEXT[lang]["back"], callback_data=f"back:{lang}")])
    message_text = (
        TEXT[lang]["packages"].format(game=game["name"])
        if packages
        else TEXT[lang]["coming_soon"].format(game=game["name"])
    )
    await callback.message.edit_text(
        message_text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("pack:"))
async def preview_package(callback: CallbackQuery) -> None:
    _, lang, slug, package_id = callback.data.split(":", 3)
    game = GAMES.get(slug)
    if lang not in TEXT or game is None:
        await callback.answer("Unavailable", show_alert=True)
        return
    packages = await catalog.list_packages(slug)
    package = next((item for item in packages if item.id == package_id), None)
    if package is None:
        await callback.answer("Unavailable", show_alert=True)
        return
    text = TEXT[lang]["preview"].format(
        game=game["name"], package=package.name, price=package.price_uzs
    )
    await callback.message.edit_text(text, reply_markup=_games_keyboard(lang))
    await callback.answer("DEMO only")


@router.callback_query(F.data.startswith("back:"))
async def back_to_games(callback: CallbackQuery) -> None:
    lang = callback.data.split(":", 1)[1]
    if lang not in TEXT:
        await callback.answer("Unknown language", show_alert=True)
        return
    await callback.message.edit_text(TEXT[lang]["choose"], reply_markup=_games_keyboard(lang))
    await callback.answer()


async def main() -> None:
    configured_token = get_settings().bot_token
    token = configured_token.get_secret_value().strip() if configured_token else ""
    if not token:
        raise RuntimeError("BOT_TOKEN is required to run the Telegram preview bot.")
    bot = Bot(token=token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    try:
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
