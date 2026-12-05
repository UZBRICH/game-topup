"""Aiogram bot for the demo storefront and phone-verified account registration."""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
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


def _language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇺🇿 Oʻzbekcha", callback_data="lang:uz"),
         InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
         InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en")]
    ])


@router.message(CommandStart())
async def start(message: Message) -> None:
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Share my phone number / Telefon raqamimni ulashish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await message.answer(
        "Welcome to Game Top-Up! To create your demo account, share your own phone number using the button below.\n"
        "Game Top-Up akkauntini yaratish uchun pastdagi tugma orqali o‘z telefon raqamingizni ulashing.",
        reply_markup=keyboard,
    )


@router.message(F.contact)
async def verify_contact(message: Message) -> None:
    """Verify a user's own contact with one lookup and an immediate acknowledgement."""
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
            # Fetch the Telegram identity and possible phone owner in one database round trip.
            result = await session.execute(
                select(TelegramIdentity).where(
                    or_(
                        TelegramIdentity.telegram_user_id == sender.id,
                        TelegramIdentity.phone_number == phone,
                    )
                )
            )
            matches = result.scalars().all()
            identity = next(
                (item for item in matches if item.telegram_user_id == sender.id),
                None,
            )
            phone_owner = next(
                (item for item in matches if item.phone_number == phone),
                None,
            )

            if phone_owner is not None and phone_owner.telegram_user_id != sender.id:
                conflict = True
            elif identity is None:
                # Assign the UUID before flush so both rows can be inserted in one commit.
                user = User(id=uuid.uuid4(), preferred_language="uz")
                session.add(user)
                session.add(
                    TelegramIdentity(
                        user_id=user.id,
                        telegram_user_id=sender.id,
                        phone_number=phone,
                        phone_verified_at=now,
                    )
                )
            else:
                identity.phone_number = phone
                identity.phone_verified_at = now

            if not conflict:
                try:
                    await session.commit()
                except IntegrityError:
                    # A duplicate update may win the unique-constraint race.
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
                        # Do not disguise unrelated database constraint failures as phone conflicts.
                        raise
    except Exception:
        logger.exception("Telegram contact verification failed.")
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


@router.callback_query(F.data.startswith("lang:"))
async def choose_language(callback: CallbackQuery) -> None:
    lang = callback.data.split(":")[1]
    if lang not in TEXT:
        await callback.answer("Unknown language", show_alert=True)
        return
    await callback.message.edit_text(TEXT[lang]["welcome"], reply_markup=_games_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data.startswith("game:"))
async def choose_game(callback: CallbackQuery) -> None:
    _, lang, slug = callback.data.split(":", 2)
    game = GAMES.get(slug)
    if lang not in TEXT or game is None:
        await callback.answer("Unavailable", show_alert=True)
        return
    rows = [
        [InlineKeyboardButton(text=f"{name} — {price:,} UZS (DEMO)", callback_data=f"pack:{lang}:{slug}:{package_id}")]
        for package_id, name, price in game["packages"]
    ]
    rows.append([InlineKeyboardButton(text=TEXT[lang]["back"], callback_data=f"back:{lang}")])
    await callback.message.edit_text(
        TEXT[lang]["packages"].format(game=game["name"]),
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
    package = next((p for p in game["packages"] if p[0] == package_id), None)
    if package is None:
        await callback.answer("Unavailable", show_alert=True)
        return
    _, name, price = package
    text = TEXT[lang]["preview"].format(game=game["name"], package=name, price=price)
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
    asyncio.run(main())\n\n    except Exception:\n        logger.exception("Telegram contact verification failed.")\n        await status_message.edit_text(\n            "⚠️ I could not verify your contact right now. Please try sharing it again in a moment."\n        )\n        return
