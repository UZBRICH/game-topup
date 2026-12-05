"""Translations (uz, ru, en) and UZS formatting."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

LANGUAGES = ("uz", "ru", "en")
DEFAULT_LANGUAGE = "uz"
LANGUAGE_NAMES = {"uz": "Oʻzbekcha", "ru": "Русский", "en": "English"}
CURRENCY_UNIT = {"uz": "soʻm", "ru": "сум", "en": "UZS"}

_LOCALES = Path(__file__).parent / "locales"
_NBSP = "\u00a0"


@lru_cache
def load_messages(lang: str) -> dict[str, str]:
    return json.loads((_LOCALES / f"{lang}.json").read_text(encoding="utf-8"))


def translate(lang: str, key: str, **params: object) -> str:
    """Return the message for ``key``; fall back to Uzbek, then English, then the key itself."""
    for code in (lang, DEFAULT_LANGUAGE, "en"):
        message = load_messages(code).get(key)
        if message is not None:
            return message.format(**params) if params else message
    return key


def format_uzs(amount: int, lang: str) -> str:
    """Format an integer UZS amount, e.g. ``150 000 soʻm`` (non-breaking spaces)."""
    grouped = f"{int(amount):,}".replace(",", _NBSP)
    return f"{grouped}{_NBSP}{CURRENCY_UNIT.get(lang, CURRENCY_UNIT['en'])}"
