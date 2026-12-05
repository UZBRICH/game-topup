"""Translations (uz, ru, en) and UZS formatting."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

LANGUAGES = ("uz", "ru", "en")
DEFAULT_LANGUAGE = "uz"
LANGUAGE_NAMES = {"uz": "Oʻzbekcha", "ru": "Русский", "en": "English"}
CURRENCY_UNIT = {"uz": "soʻm", "ru": "сум", "en": "UZS"}

_CATALOG_MESSAGES = {
    "uz": {
        "catalog.title": "Oʻyinlar va xizmatlar",
        "catalog.search.label": "Oʻyin va xizmatlarni qidirish",
        "catalog.search.placeholder": "Oʻyin yoki xizmat nomi",
        "genre.strategy": "Strategiya",
        "genre.digital_services": "Raqamli xizmatlar",
        "game.clash-of-clans.blurb": "Qishloq qurish va strategik janglar.",
        "game.telegram.blurb": "Telegram Stars va Premium xizmatlari. Hozircha faqat ko‘rib chiqish.",
        "field.telegram_username": "Telegram foydalanuvchi nomi (namuna)",
        "game.packages.empty.body": "Bu bo‘lim tayyorlanmoqda. Hozircha paketlar va haqiqiy buyurtmalar mavjud emas.",
    },
    "ru": {
        "catalog.title": "Игры и сервисы",
        "catalog.search.label": "Поиск игр и сервисов",
        "catalog.search.placeholder": "Название игры или сервиса",
        "genre.strategy": "Стратегия",
        "genre.digital_services": "Цифровые сервисы",
        "game.clash-of-clans.blurb": "Строительство деревни и стратегические сражения.",
        "game.telegram.blurb": "Сервисы Telegram Stars и Premium. Пока доступен только просмотр.",
        "field.telegram_username": "Имя пользователя Telegram (пример)",
        "game.packages.empty.body": "Этот раздел готовится. Пакеты и реальные заказы пока недоступны.",
    },
    "en": {
        "catalog.title": "Games & services",
        "catalog.search.label": "Search games and services",
        "catalog.search.placeholder": "Search a game or service",
        "genre.strategy": "Strategy",
        "genre.digital_services": "Digital services",
        "game.clash-of-clans.blurb": "Build your village and plan strategic battles.",
        "game.telegram.blurb": "Telegram Stars and Premium services. Preview only for now.",
        "field.telegram_username": "Telegram username (sample)",
        "game.packages.empty.body": "This section is being prepared. Packages and real orders are not available yet.",
    },
}

_LOCALES = Path(__file__).parent / "locales"
_NBSP = "\u00a0"


@lru_cache
def load_messages(lang: str) -> dict[str, str]:
    return json.loads((_LOCALES / f"{lang}.json").read_text(encoding="utf-8"))


def translate(lang: str, key: str, **params: object) -> str:
    """Return the message for ``key``; fall back to Uzbek, then English, then the key itself."""
    for code in (lang, DEFAULT_LANGUAGE, "en"):
        message = _CATALOG_MESSAGES.get(code, {}).get(key) or load_messages(code).get(key)
        if message is not None:
            return message.format(**params) if params else message
    return key


def format_uzs(amount: int, lang: str) -> str:
    """Format an integer UZS amount, e.g. ``150 000 soʻm`` (non-breaking spaces)."""
    grouped = f"{int(amount):,}".replace(",", _NBSP)
    return f"{grouped}{_NBSP}{CURRENCY_UNIT.get(lang, CURRENCY_UNIT['en'])}"
