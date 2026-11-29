"""Clearly labelled sample catalog shared by the Telegram bot and Mini App.

Prices and package quantities are illustrative only. They are not live offers.
"""

import json
from pathlib import Path

_CATALOG_PATH = Path(__file__).resolve().parents[1] / "web" / "static" / "data" / "demo-catalog.json"
_CATALOG = json.loads(_CATALOG_PATH.read_text(encoding="utf-8"))
GAMES = {
    game["slug"]: {
        "name": game["name"],
        "emoji": game["emoji"],
        "packages": [
            (package["id"], package["name"], package["price_uzs"])
            for package in game["packages"]
        ],
    }
    for game in _CATALOG["games"]
}

TEXT = {
    "uz": {
        "welcome": "Game Top-Up demo doʻkoniga xush kelibsiz! 🎮\\n\\nBu faqat ko‘rib chiqish versiyasi. Narxlar namunaviy, to‘lov va haqiqiy top-up ishlamaydi.",
        "choose": "O‘yinni tanlang:", "packages": "📦 {game} uchun demo paketni tanlang:",
        "preview": "🧾 DEMO BUYURTMA\\nO‘yin: {game}\\nPaket: {package}\\nNamunaviy narx: {price:,} UZS\\n\\nBu haqiqiy buyurtma emas. To‘lov amalga oshirilmadi.",
        "back": "⬅️ O‘yinlar", "open": "📱 Mini App’ni ochish", "mini_unset": "Mini App havolasi hali sozlanmagan.",
        "language": "Tilni tanlang:",
    },
    "ru": {
        "welcome": "Добро пожаловать в демо-магазин Game Top-Up! 🎮\\n\\nЭто только предварительная версия. Цены примерные; оплата и реальные пополнения отключены.",
        "choose": "Выберите игру:", "packages": "📦 Выберите демо-пакет для {game}:",
        "preview": "🧾 ДЕМО-ЗАКАЗ\\nИгра: {game}\\nПакет: {package}\\nПримерная цена: {price:,} UZS\\n\\nЭто не реальный заказ. Оплата не выполнялась.",
        "back": "⬅️ Игры", "open": "📱 Открыть Mini App", "mini_unset": "Ссылка на Mini App ещё не настроена.",
        "language": "Выберите язык:",
    },
    "en": {
        "welcome": "Welcome to the Game Top-Up demo store! 🎮\\n\\nThis is a preview only. Prices are illustrative; payments and real top-ups are disabled.",
        "choose": "Choose a game:", "packages": "📦 Choose a demo package for {game}:",
        "preview": "🧾 DEMO ORDER\\nGame: {game}\\nPackage: {package}\\nSample price: {price:,} UZS\\n\\nThis is not a real order. No payment was made.",
        "back": "⬅️ Games", "open": "📱 Open Mini App", "mini_unset": "The Mini App URL is not configured yet.",
        "language": "Choose your language:",
    },
}

MINIAPP_TEXT = {
    "uz": {"title": "O‘yinni tanlang", "package": "Paket", "player": "O‘yinchi ID (namuna)", "preview": "Buyurtmani ko‘rish", "demo": "DEMO — haqiqiy to‘lov yoki top-up mavjud emas", "total": "Namunaviy narx", "done": "Bu faqat namuna. Buyurtma yaratilmadi va to‘lov amalga oshirilmadi."},
    "ru": {"title": "Выберите игру", "package": "Пакет", "player": "ID игрока (пример)", "preview": "Предпросмотр заказа", "demo": "ДЕМО — реальные платежи и пополнения отключены", "total": "Примерная цена", "done": "Это только пример. Заказ не создан, оплата не выполнялась."},
    "en": {"title": "Choose a game", "package": "Package", "player": "Player ID (sample)", "preview": "Preview order", "demo": "DEMO — real payments and top-ups are disabled", "total": "Sample price", "done": "Preview only. No order was created and no payment was made."},
}
