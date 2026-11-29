"""Clearly labelled sample catalog shared by the Telegram bot and Mini App.

Prices and package quantities are illustrative only. They are not live offers.
"""

GAMES = {
    "pubg-mobile": {
        "name": "PUBG Mobile", "emoji": "🎯",
        "packages": [("pubg-60", "60 UC", 15000), ("pubg-325", "325 UC", 75000), ("pubg-660", "660 UC", 145000)],
    },
    "mobile-legends": {
        "name": "Mobile Legends", "emoji": "⚔️",
        "packages": [("ml-86", "86 Diamonds", 18000), ("ml-172", "172 Diamonds", 35000), ("ml-257", "257 Diamonds", 52000)],
    },
    "free-fire": {
        "name": "Free Fire", "emoji": "🔥",
        "packages": [("ff-100", "100 Diamonds", 16000), ("ff-310", "310 Diamonds", 47000), ("ff-520", "520 Diamonds", 77000)],
    },
    "roblox": {
        "name": "Roblox", "emoji": "🧱",
        "packages": [("rbx-80", "80 Robux", 18000), ("rbx-400", "400 Robux", 85000), ("rbx-800", "800 Robux", 165000)],
    },
    "brawl-stars": {
        "name": "Brawl Stars", "emoji": "⭐",
        "packages": [("bs-30", "30 Gems", 18000), ("bs-80", "80 Gems", 42000), ("bs-170", "170 Gems", 85000)],
    },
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
