import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from app.web.games import GAMES, GENRES
from app.web.i18n import LANGUAGES, format_uzs, load_messages, translate

WEB = Path(__file__).resolve().parent.parent / "app" / "web"
PLACEHOLDER = re.compile(r"{(\w+)}")


def test_all_languages_have_identical_keys():
    keys = {lang: set(load_messages(lang)) for lang in LANGUAGES}
    assert keys["uz"] == keys["ru"] == keys["en"]


def test_no_empty_messages_and_placeholders_match_english():
    english = load_messages("en")
    for lang in ("uz", "ru"):
        for key, message in load_messages(lang).items():
            assert message.strip(), f"{lang}:{key} is empty"
            assert set(PLACEHOLDER.findall(message)) == set(PLACEHOLDER.findall(english[key])), (
                f"{lang}:{key} placeholders differ"
            )


def test_uzbek_uses_the_modifier_letter_not_an_ascii_apostrophe():
    text = (WEB / "locales" / "uz.json").read_text(encoding="utf-8")
    assert not re.search(r"[oOgG]'", text)


def test_every_key_used_in_templates_and_game_data_exists():
    english = load_messages("en")
    used = set()
    for template in (WEB / "templates").rglob("*.html"):
        found = re.findall(r"\bt\(\s*'([^']+)'", template.read_text(encoding="utf-8"))
        used |= {key for key in found if not key.endswith(".")}  # "genre." ~ x is built dynamically
    used |= {field.label_key for game in GAMES for field in game.fields}
    used |= {f"game.{game.slug}.blurb" for game in GAMES}
    used |= {f"genre.{genre}" for genre in GENRES}
    assert used - set(english) == set()


def test_translate_falls_back_to_key_for_unknown_messages():
    assert translate("ru", "no.such.key") == "no.such.key"
    assert translate("en", "meta.game.title", game="Roblox", site="S") == "Roblox top-up | S"


@pytest.mark.parametrize(
    ("amount", "lang", "expected"),
    [
        (500, "en", "500\u00a0UZS"),
        (45000, "uz", "45\u00a0000\u00a0soʻm"),
        (1250000, "ru", "1\u00a0250\u00a0000\u00a0сум"),
    ],
)
def test_format_uzs(amount, lang, expected):
    assert format_uzs(amount, lang) == expected


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_javascript_formatter_matches_python():
    script = (
        f"import {{ formatUzs }} from '{(WEB / 'static' / 'js' / 'format.js').as_uri()}';"
        "console.log(JSON.stringify([500, 45000, 1250000, 999999999].map((n) => formatUzs(n, 'U'))));"
    )
    output = subprocess.run(
        ["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True
    ).stdout
    expected = [format_uzs(n, "en").replace("UZS", "U") for n in (500, 45000, 1250000, 999999999)]
    assert json.loads(output) == expected


@pytest.mark.parametrize(
    ("lang", "expected_badge"),
    [
        ("uz", "Faqat demo rejim"),
        ("ru", "Только демо-режим"),
        ("en", "Demo mode only"),
    ],
)
def test_storefront_copy_does_not_imply_live_payment(lang, expected_badge):
    messages = load_messages(lang)
    assert messages["hero.trust.pay"] == expected_badge
    assert not re.search(r"\bClick\b", messages["hero.lead"], flags=re.IGNORECASE)
    assert not re.search(r"\bPayme\b", messages["hero.lead"], flags=re.IGNORECASE)
    assert not re.search(r"\bClick\b", messages["meta.home.description"], flags=re.IGNORECASE)
    assert not re.search(r"\bPayme\b", messages["meta.home.description"], flags=re.IGNORECASE)
    assert "demo" in messages["hero.lead"].lower() or "demo" in messages["hero.trust.pay"].lower() or lang != "en"
    assert not re.search(r"\\bClick\\b", messages["meta.game.description"], flags=re.IGNORECASE)
    assert not re.search(r"\\bPayme\\b", messages["meta.game.description"], flags=re.IGNORECASE)
    assert not re.search(r"\\bClick\\b", messages["meta.checkout.description"], flags=re.IGNORECASE)
    assert not re.search(r"\\bPayme\\b", messages["meta.checkout.description"], flags=re.IGNORECASE)
    assert "demo" in messages["checkout.submit"].lower() or lang != "en"
