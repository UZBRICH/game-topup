const language = document.body.dataset.lang || "uz";
const translations = {
  uz: {
    "demo": "DEMO — haqiqiy to‘lovlar va o‘yin to‘ldirishlari mavjud emas",
    "home.eyebrow": "SIZNING O‘YIN MARKAZINGIZ",
    "home.title": "O‘yiningizni yangi bosqichga olib chiqing.",
    "home.subtitle": "Sevimli o‘yinlaringiz va to‘ldirish namunalari — barchasi bir joyda.",
    "home.trust": "Paketlarni ko‘ring va buyurtma namunasini tekshiring. Ilova hozir demo rejimida.",
    "account.label": "O‘YINCHI AKKAUNTI",
    "account.guest": "Akkauntingiz",
    "account.checking": "Telegram akkaunti tekshirilmoqda…",
    "account.open": "Akkauntingizni ulash uchun Mini App’ni Telegram botidagi tugma orqali oching.",
    "account.unregistered": "Akkaunt hali ro‘yxatdan o‘tmagan.",
    "account.verified": "Telefon tasdiqlandi. Xush kelibsiz, {name}!",
    "account.error": "Akkauntni tekshirib bo‘lmadi. Mini App’ni bot tugmasi orqali qayta oching.",
    "account.register": "Ro‘yxatdan o‘tish uchun botni ishga tushiring va o‘z telefon raqamingizni ulashing.",
    "wallet.label": "DEMO HAMYON BALANSI",
    "wallet.note": "Faqat namuna balansi. Haqiqiy mablag‘ emas va ishlatib bo‘lmaydi.",
    "games.eyebrow": "KEYINGI O‘YINNI TANLANG",
    "games.featured": "O‘yinlar va xizmatlar",
    "games.title": "O‘yinni tanlang",
    "games.subtitle": "O‘yinni va paketni tanlang, so‘ng buyurtma namunasini ko‘ring.",
    "games.cta": "Tanlash",
    "common.viewAll": "Barchasi ↗",
    "common.game": "O‘yin",
    "common.package": "Paket",
    "common.player": "O‘yinchi ID (namuna)",
    "common.playerNote": "Faqat namuna ma’lumotidan foydalaning. Buyurtma saqlansa ham, haqiqiy to‘lov yoki to‘ldirish bo‘lmaydi.",
    "common.playerId": "O‘yinchi ID",
    "common.userId": "User ID",
    "common.zoneId": "Zone ID",
    "common.username": "Foydalanuvchi nomi",
    "common.playerTag": "O‘yinchi tegi",
    "field.hint.playerId": "Profilingizda ko‘rsatilgan raqamli Player ID’ni kiriting, taxallusni emas.",
    "field.hint.mlUserId": "Profilingizdagi User ID’ni kiriting. Uni Zone ID bilan qo‘shmang.",
    "field.hint.mlZoneId": "User ID yonida ko‘rsatilgan Zone ID’ni kiriting.",
    "field.hint.robloxUsername": "Roblox foydalanuvchi nomini kiriting, ko‘rinadigan ismni emas.",
    "field.hint.telegramUsername": "Telegram foydalanuvchi nomini bo‘sh joylarsiz kiriting."
    "field.hint.playerTag": "Profilingizda ko‘rsatilgan tegni # belgisi bilan birga aynan kiriting.",
    "common.saveDemo": "Demo buyurtmani saqlash",
    "common.savingDemo": "Saqlanmoqda…",
    "common.demoOrderNote": "Bu faqat demo buyurtmani saqlaydi. To‘lov ham, o‘yinni to‘ldirish ham amalga oshmaydi.",
    "common.loginRequired": "Demo buyurtmani saqlash uchun Telegram akkauntingizni bot orqali tasdiqlang.",
    "common.fieldsRequired": "Davom etish uchun barcha o‘yin maydonlarini to‘ldiring.",
    "common.demoOrderError": "Demo buyurtmani saqlab bo‘lmadi. Qayta urinib ko‘ring.",
    "common.playerNote": "Faqat namuna ma’lumotidan foydalaning — ID yuborilmaydi.",
    "common.preview": "Buyurtmani ko‘rish",
    "common.total": "Namuna narxi",
    "common.done": "Bu faqat namuna. Buyurtma yaratilmadi va to‘lov amalga oshirilmadi.",
    "common.comingSoon": "Paketlar tez orada — hozircha faqat ko‘rib chiqish",
    "common.order": "DEMO BUYURTMA",
    "catalog.error": "Demo katalogni yuklab bo‘lmadi. Keyinroq qayta urinib ko‘ring.",
    "orders.eyebrow": "FAOLIYATINGIZ",
    "orders.title": "Buyurtmalar",
    "orders.emptyTitle": "Hozircha buyurtmalar yo‘q",
    "orders.emptyText": "Sayt orqali rasmiylashtirilgan demo buyurtmalaringiz shu yerda ko‘rinadi.",
    "orders.loadingTitle": "Buyurtmalar yuklanmoqda",
    "orders.loadingText": "Shaxsiy buyurtmalar tarixi tekshirilmoqda…",
    "orders.connectTitle": "Telegram akkauntingizni ulang",
    "orders.connectText": "Buyurtmalarni ko‘rish uchun bot orqali telefon raqamingizni tasdiqlang.",
    "orders.errorTitle": "Buyurtmalarni yuklab bo‘lmadi",
    "orders.errorText": "Internetni tekshiring va qayta urinib ko‘ring.",
    "orders.refresh": "Buyurtmalarni yangilash",
    "orders.number": "Buyurtma",
    "orders.created": "Yaratilgan",
    "orders.timeline": "Buyurtma tarixi",
    "orders.event.created": "Buyurtma yaratildi",
    "orders.event.changed": "Holat o‘zgartirildi",
    "orders.status.demo_created": "Yangi",
    "orders.status.demo_reviewing": "Ko‘rib chiqilmoqda",
    "orders.status.demo_completed": "Yakunlangan",
    "orders.status.demo_cancelled": "Bekor qilingan",
    "orders.cta": "O‘yinlarni ko‘rish",
    "profile.eyebrow": "O‘YINCHI SOZLAMALARI",
    "profile.title": "Profil",
    "profile.guest": "Telegram o‘yinchisi",
    "profile.connect": "Telegram bot orqali akkauntni ulang.",
    "profile.language": "Til",
    "profile.theme": "Ko‘rinish",
    "profile.demo": "Demo rejimi yoqilgan. Haqiqiy to‘lovlar va o‘yin to‘ldirishlari mavjud emas.",
    "support.title": "Mijozlarni qo‘llab-quvvatlash",
    "support.lead": "Do‘kon jamoasiga xabar yuboring va javoblarni shu yerda kuzating.",
    "support.connectTitle": "Tasdiqlangan Telegram akkauntingizni ulang",
    "support.connectText": "Yordam xizmatiga yozish uchun bot orqali telefon raqamingizni tasdiqlang.",
    "support.subject": "Mavzu",
    "support.order": "Buyurtma raqami (ixtiyoriy)",
    "support.message": "Xabar",
    "support.send": "Xabar yuborish",
    "support.sending": "Yuborilmoqda…",
    "support.sent": "Xabaringiz yuborildi.",
    "support.sendError": "Xabarni yuborib bo‘lmadi. Qayta urinib ko‘ring.",
    "support.loadError": "Murojaatlarni yuklab bo‘lmadi.",
    "support.tickets": "Murojaatlaringiz",
    "support.refresh": "Yangilash",
    "support.emptyTitle": "Hozircha murojaatlar yo‘q",
    "support.emptyText": "Yuqorida murojaat yarating, jamoa javobi shu yerda ko‘rinadi.",
    "support.loading": "Murojaatlar yuklanmoqda…",
    "support.customer": "Siz",
    "support.operator": "Do‘kon jamoasi",
    "support.reply": "Javob yozish",
    "support.replyPlaceholder": "Xabaringiz…",
    "support.replySent": "Javob yuborildi.",
    "support.status.open": "Ochiq",
    "support.status.in_progress": "Jarayonda",
    "support.status.waiting_customer": "Sizning javobingiz kutilmoqda",
    "support.status.closed": "Yopilgan",
    "nav.home": "Bosh sahifa",
    "nav.games": "O‘yinlar",
    "nav.orders": "Buyurtmalar",
    "nav.profile": "Profil",
    "theme.light": "Yorug‘ rejim",
    "theme.dark": "Tungi rejim"
  },
  ru: {
    "demo": "ДЕМО — реальные платежи и пополнения отключены",
    "home.eyebrow": "ВАШ ИГРОВОЙ ЦЕНТР",
    "home.title": "Прокачай свою игру.",
    "home.subtitle": "Любимые игры и предварительный просмотр пополнений в одном месте.",
    "home.trust": "Выбирайте пакеты и просматривайте заказ. Сейчас приложение работает в демо-режиме.",
    "account.label": "АККАУНТ ИГРОКА",
    "account.guest": "Ваш аккаунт",
    "account.checking": "Проверяем аккаунт Telegram…",
    "account.open": "Откройте Mini App кнопкой в Telegram-боте, чтобы подключить аккаунт.",
    "account.unregistered": "Аккаунт ещё не зарегистрирован.",
    "account.verified": "Телефон подтверждён. Добро пожаловать, {name}!",
    "account.error": "Не удалось проверить аккаунт. Откройте Mini App повторно кнопкой бота.",
    "account.register": "Запустите бота и поделитесь своим номером телефона для регистрации.",
    "wallet.label": "БАЛАНС ДЕМО-КОШЕЛЬКА",
    "wallet.note": "Только демонстрационный баланс. Это не реальные и не расходуемые средства.",
    "games.eyebrow": "ВЫБЕРИТЕ СЛЕДУЮЩУЮ ИГРУ",
    "games.featured": "Игры и сервисы",
    "games.title": "Выберите игру",
    "games.subtitle": "Выберите игру и пакет, затем просмотрите заказ.",
    "games.cta": "Выбрать",
    "common.viewAll": "Все игры ↗",
    "common.game": "Игра",
    "common.package": "Пакет",
    "common.player": "ID игрока (пример)",
    "common.playerNote": "Используйте примерные данные. Даже сохранённый демо-заказ не запускает оплату или пополнение.",
    "common.playerId": "ID игрока",
    "common.userId": "User ID",
    "common.zoneId": "Zone ID",
    "common.username": "Имя пользователя",
    "common.playerTag": "Тег игрока",
    "field.hint.playerId": "Укажите числовой Player ID из игрового профиля, а не имя игрока.",
    "field.hint.mlUserId": "Укажите User ID из профиля. Не объединяйте его с Zone ID.",
    "field.hint.mlZoneId": "Укажите Zone ID рядом с User ID.",
    "field.hint.robloxUsername": "Укажите имя пользователя Roblox, а не отображаемое имя.",
    "field.hint.telegramUsername": "Укажите имя пользователя Telegram без пробелов.",
    "field.hint.playerTag": "Введите тег игрока точно как в профиле, включая символ #.",
    "common.saveDemo": "Сохранить демо-заказ",
    "common.savingDemo": "Сохраняем…",
    "common.demoOrderNote": "Сохраняется только демо-заказ. Оплата и пополнение не выполняются.",
    "common.loginRequired": "Подтвердите аккаунт Telegram через бота, чтобы сохранить демо-заказ.",
    "common.fieldsRequired": "Заполните все поля игры, чтобы продолжить.",
    "common.demoOrderError": "Не удалось сохранить демо-заказ. Попробуйте ещё раз.",
    "common.playerNote": "Используйте только пример — ID никуда не отправляется.",
    "common.preview": "Предпросмотр заказа",
    "common.total": "Примерная цена",
    "common.done": "Это только пример. Заказ не создан, оплата не выполнялась.",
    "common.comingSoon": "Пакеты скоро появятся — пока только просмотр",
    "common.order": "ДЕМО-ЗАКАЗ",
    "catalog.error": "Не удалось загрузить демо-каталог. Попробуйте позже.",
    "orders.eyebrow": "ВАША АКТИВНОСТЬ",
    "orders.title": "Заказы",
    "orders.emptyTitle": "Заказов пока нет",
    "orders.emptyText": "Здесь отображаются демо-заказы, оформленные на сайте.",
    "orders.loadingTitle": "Загружаем заказы",
    "orders.loadingText": "Проверяем вашу личную историю заказов…",
    "orders.connectTitle": "Подключите аккаунт Telegram",
    "orders.connectText": "Подтвердите номер телефона через бота, чтобы видеть свои заказы.",
    "orders.errorTitle": "Не удалось загрузить заказы",
    "orders.errorText": "Проверьте подключение к интернету и попробуйте снова.",
    "orders.refresh": "Обновить заказы",
    "orders.number": "Заказ",
    "orders.created": "Создан",
    "orders.timeline": "История заказа",
    "orders.event.created": "Заказ создан",
    "orders.event.changed": "Статус изменён",
    "orders.status.demo_created": "Новый",
    "orders.status.demo_reviewing": "На рассмотрении",
    "orders.status.demo_completed": "Завершён",
    "orders.status.demo_cancelled": "Отменён",
    "orders.cta": "Выбрать игру",
    "profile.eyebrow": "НАСТРОЙКИ ИГРОКА",
    "profile.title": "Профиль",
    "profile.guest": "Игрок Telegram",
    "profile.connect": "Подключите аккаунт через Telegram-бота.",
    "profile.language": "Язык",
    "profile.theme": "Оформление",
    "profile.demo": "Включён демо-режим. Реальные платежи и пополнения недоступны.",
    "support.title": "Служба поддержки",
    "support.lead": "Напишите команде магазина и следите за ответами здесь.",
    "support.connectTitle": "Подключите подтверждённый аккаунт Telegram",
    "support.connectText": "Подтвердите телефон через бота, чтобы обратиться в поддержку.",
    "support.subject": "Тема",
    "support.order": "Номер заказа (необязательно)",
    "support.message": "Сообщение",
    "support.send": "Отправить сообщение",
    "support.sending": "Отправка…",
    "support.sent": "Ваше сообщение отправлено.",
    "support.sendError": "Не удалось отправить сообщение. Попробуйте ещё раз.",
    "support.loadError": "Не удалось загрузить обращения.",
    "support.tickets": "Ваши обращения",
    "support.refresh": "Обновить",
    "support.emptyTitle": "Обращений пока нет",
    "support.emptyText": "Создайте обращение выше — ответ команды появится здесь.",
    "support.loading": "Загружаем обращения…",
    "support.customer": "Вы",
    "support.operator": "Команда магазина",
    "support.reply": "Ответить",
    "support.replyPlaceholder": "Ваше сообщение…",
    "support.replySent": "Ответ отправлен.",
    "support.status.open": "Открыто",
    "support.status.in_progress": "В работе",
    "support.status.waiting_customer": "Ожидается ваш ответ",
    "support.status.closed": "Закрыто",
    "nav.home": "Главная",
    "nav.games": "Игры",
    "nav.orders": "Заказы",
    "nav.profile": "Профиль",
    "theme.light": "Светлая тема",
    "theme.dark": "Тёмная тема"
  },
  en: {
    "demo": "DEMO — real payments and top-ups are disabled",
    "home.eyebrow": "YOUR GAMING HUB",
    "home.title": "Level up your game.",
    "home.subtitle": "Your favorite games and top-up previews, all in one place.",
    "home.trust": "Explore packages and preview your order. This Mini App is currently in demo mode.",
    "account.label": "PLAYER ACCOUNT",
    "account.guest": "Your account",
    "account.checking": "Checking Telegram account…",
    "account.open": "Open the Mini App from your Telegram bot to connect your account.",
    "account.unregistered": "Your account is not registered yet.",
    "account.verified": "Phone verified. Welcome, {name}!",
    "account.error": "Could not verify your account. Reopen the Mini App using the bot button.",
    "account.register": "Start the bot and share your own phone number to register.",
    "wallet.label": "DEMO WALLET BALANCE",
    "wallet.note": "Illustrative balance only. No real funds are stored or spendable.",
    "games.eyebrow": "PICK YOUR NEXT MOVE",
    "games.featured": "Games & services",
    "games.title": "Choose a game",
    "games.subtitle": "Select a game, choose a package and preview your order.",
    "games.cta": "Select",
    "common.viewAll": "View all ↗",
    "common.game": "Game",
    "common.package": "Package",
    "common.player": "Player ID (sample)",
    "common.playerNote": "Use sample details. Even a saved demo order does not trigger payment or a game top-up.",
    "common.playerId": "Player ID",
    "common.userId": "User ID",
    "common.zoneId": "Zone ID",
    "common.username": "Username",
    "common.playerTag": "Player tag",
    "field.hint.playerId": "Enter the numeric Player ID shown in your in-game profile, not your nickname.",
    "field.hint.mlUserId": "Enter the User ID from your profile. Keep it separate from the Zone ID.",
    "field.hint.mlZoneId": "Enter the Zone ID shown next to your User ID.",
    "field.hint.robloxUsername": "Enter your Roblox username, not your display name.",
    "field.hint.telegramUsername": "Enter the Telegram username without spaces.",
    "field.hint.playerTag": "Enter the player tag exactly as shown in your profile, including the # symbol.",
    "common.saveDemo": "Save demo order",
    "common.savingDemo": "Saving…",
    "common.demoOrderNote": "This saves a demo order only. No payment or game top-up takes place.",
    "common.loginRequired": "Verify your Telegram account through the bot to save a demo order.",
    "common.fieldsRequired": "Complete all game account fields to continue.",
    "common.demoOrderError": "Could not save the demo order. Please try again.",
    "common.playerNote": "Use sample data only — your ID is not sent anywhere.",
    "common.preview": "Preview order",
    "common.total": "Sample price",
    "common.done": "Preview only. No order was created and no payment was made.",
    "common.comingSoon": "Packages coming soon — preview only",
    "common.order": "DEMO ORDER",
    "catalog.error": "Demo catalog could not be loaded. Please try again later.",
    "orders.eyebrow": "YOUR ACTIVITY",
    "orders.title": "Orders",
    "orders.emptyTitle": "No orders yet",
    "orders.emptyText": "Demo orders placed through the website will appear here.",
    "orders.loadingTitle": "Loading your orders",
    "orders.loadingText": "Checking your private order history…",
    "orders.connectTitle": "Connect your Telegram account",
    "orders.connectText": "Verify your phone number through the bot to view your orders.",
    "orders.errorTitle": "Could not load orders",
    "orders.errorText": "Check your connection and try again.",
    "orders.refresh": "Refresh orders",
    "orders.number": "Order",
    "orders.created": "Created",
    "orders.timeline": "Order activity",
    "orders.event.created": "Order created",
    "orders.event.changed": "Status changed",
    "orders.status.demo_created": "New",
    "orders.status.demo_reviewing": "Under review",
    "orders.status.demo_completed": "Completed",
    "orders.status.demo_cancelled": "Cancelled",
    "orders.cta": "Explore games",
    "profile.eyebrow": "PLAYER SETTINGS",
    "profile.title": "Profile",
    "profile.guest": "Telegram player",
    "profile.connect": "Connect through the Telegram bot.",
    "profile.language": "Language",
    "profile.theme": "Appearance",
    "profile.demo": "Demo mode is enabled. No real payments or top-ups are available.",
    "support.title": "Customer support",
    "support.lead": "Message the store team and follow their replies here.",
    "support.connectTitle": "Connect your verified Telegram account",
    "support.connectText": "Verify your phone through the bot to contact support.",
    "support.subject": "Subject",
    "support.order": "Order number (optional)",
    "support.message": "Message",
    "support.send": "Send message",
    "support.sending": "Sending…",
    "support.sent": "Your message was sent.",
    "support.sendError": "Could not send your message. Please try again.",
    "support.loadError": "Could not load support requests.",
    "support.tickets": "Your support requests",
    "support.refresh": "Refresh",
    "support.emptyTitle": "No support requests yet",
    "support.emptyText": "Create a request above and the team will reply here.",
    "support.loading": "Loading support requests…",
    "support.customer": "You",
    "support.operator": "Store team",
    "support.reply": "Reply",
    "support.replyPlaceholder": "Your message…",
    "support.replySent": "Your reply was sent.",
    "support.status.open": "Open",
    "support.status.in_progress": "In progress",
    "support.status.waiting_customer": "Waiting for your reply",
    "support.status.closed": "Closed",
    "nav.home": "Home",
    "nav.games": "Games",
    "nav.orders": "Orders",
    "nav.profile": "Profile",
    "theme.light": "Light mode",
    "theme.dark": "Dark mode"
  }
};

const t = (key) => translations[language]?.[key] || translations.en[key] || key;
const money = value => new Intl.NumberFormat(language === "en" ? "en-US" : language === "ru" ? "ru-RU" : "uz-UZ").format(value) + " UZS";
const gameSelect = document.querySelector("#game-select");
const packageSelect = document.querySelector("#package-select");
const result = document.querySelector("#preview-result");
const featuredGames = document.querySelector("#featured-games");
let catalog;
let currentInitData = "";
let miniappAccountRegistered = false;
const GAME_ACCOUNT_FIELDS = {
  "pubg-mobile": [{ name: "player_id", label: "common.playerId", hint: "field.hint.playerId", inputmode: "numeric", placeholder: "123456789", maxLength: 40 }],
  "mobile-legends": [
    { name: "user_id", label: "common.userId", hint: "field.hint.mlUserId", inputmode: "numeric", placeholder: "123456789", maxLength: 40 },
    { name: "zone_id", label: "common.zoneId", hint: "field.hint.mlZoneId", inputmode: "numeric", placeholder: "1234", maxLength: 10 }
  ],
  "clash-of-clans": [{ name: "player_tag", label: "common.playerTag", hint: "field.hint.playerTag", placeholder: "#ABC123", maxLength: 40 }],
  "telegram": [{ name: "username", label: "common.username", hint: "field.hint.telegramUsername", placeholder: "@sample", maxLength: 40 }],
  "free-fire": [{ name: "player_id", label: "common.playerId", hint: "field.hint.playerId", inputmode: "numeric", placeholder: "123456789", maxLength: 40 }],
  "roblox": [{ name: "username", label: "common.username", hint: "field.hint.robloxUsername", placeholder: "sample_username", maxLength: 40 }],
  "brawl-stars": [{ name: "player_tag", label: "common.playerTag", hint: "field.hint.playerTag", placeholder: "#ABC123", maxLength: 40 }]
};


function applyTranslations() {
  document.querySelectorAll("[data-i18n]").forEach(element => {
    const value = t(element.dataset.i18n);
    if (value) element.textContent = value;
  });
  document.querySelector("#demo-banner").textContent = t("demo");
  document.querySelector("#account-title").textContent = t("account.guest");
  document.querySelector("#profile-name").textContent = t("profile.guest");
  document.querySelector("#game-label").textContent = t("common.game");
  document.querySelector("#package-label").textContent = t("common.package");
  document.querySelector("#player-note").textContent = t("common.playerNote");
  document.querySelector("#preview-button").textContent = t("common.preview");
  gameSelect.setAttribute("aria-label", t("common.game"));
  packageSelect.setAttribute("aria-label", t("common.package"));
}

function setActiveTab(name) {
  document.querySelectorAll("[data-tab-panel]").forEach(panel => {
    panel.hidden = panel.dataset.tabPanel !== name;
  });
  document.querySelectorAll("[data-tab-target]").forEach(button => {
    if (button.dataset.tabTarget === name) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  });
  window.scrollTo({ top: 0, behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
}

document.querySelectorAll("[data-tab-target]").forEach(button => {
  button.addEventListener("click", () => setActiveTab(button.dataset.tabTarget));
});

document.querySelector("#language-button").addEventListener("click", () => {
  const next = ({ uz: "ru", ru: "en", en: "uz" })[language] || "uz";
  window.location.assign("/" + next + "/miniapp");
});

function renderPlayerFields(game) {
  const container = document.querySelector("#player-fields");
  const fields = GAME_ACCOUNT_FIELDS[game.slug] || [];
  container.hidden = !game.packages.length;
  container.replaceChildren(...fields.map(field => {
    const wrapper = document.createElement("div");
    wrapper.className = "space-y-1";
    const label = document.createElement("label");
    label.className = "field-label";
    label.htmlFor = "miniapp-field-" + field.name;
    label.textContent = t(field.label);
    const hint = document.createElement("p");
    hint.className = "field-hint";
    hint.id = "miniapp-field-hint-" + field.name;
    hint.textContent = t(field.hint);
    const input = document.createElement("input");
    input.id = "miniapp-field-" + field.name;
    input.className = "input";
    input.name = field.name;
    input.dataset.accountField = field.name;
    input.required = true;
    input.autocomplete = "off";
    input.maxLength = field.maxLength;
    input.placeholder = field.placeholder;
    input.setAttribute("aria-label", t(field.label));
    input.setAttribute("aria-describedby", hint.id);
    if (field.inputmode) input.inputMode = field.inputmode;
    wrapper.append(label, hint, input);
    return wrapper;
  }));
}

function collectAccountFields(useSampleValues = false) {
  const inputs = [...document.querySelectorAll("#player-fields [data-account-field]")];
  const account = {};
  const display = [];
  for (const input of inputs) {
    const value = input.value.trim() || (useSampleValues ? input.placeholder : "");
    account[input.dataset.accountField] = value;
    display.push(input.name + ": " + value);
  }
  return { account, display, missing: inputs.find(input => !input.value.trim()) };
}

function updateDemoOrderButton() {
  const game = catalog?.games.find(item => item.slug === gameSelect.value);
  const button = document.querySelector("#save-demo-order-button");
  if (button) button.disabled = !miniappAccountRegistered || !game || !game.packages.length;
}

function fillPackages() {
  const game = catalog?.games.find(item => item.slug === gameSelect.value);
  if (!game) return;
  packageSelect.replaceChildren();
  if (!game.packages.length) {
    const option = document.createElement("option");
    option.value = "";
    option.textContent = t("common.comingSoon");
    packageSelect.append(option);
  } else {
    packageSelect.append(...game.packages.map(item => {
      const option = document.createElement("option");
      option.value = item.id;
      option.textContent = item.name + " — " + money(item.price_uzs) + " (DEMO)";
      return option;
    }));
  }
  packageSelect.disabled = !game.packages.length;
  document.querySelector("#preview-button").disabled = !game.packages.length;
  renderPlayerFields(game);
  updateDemoOrderButton();
  result.classList.add("hidden");
}

function renderFeaturedGames() {
  featuredGames.replaceChildren(...catalog.games.map((game, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "featured-game-card";
    button.dataset.gameSlug = game.slug;
    button.setAttribute("aria-label", game.name + " — " + t("games.cta"));

    const art = document.createElement("span");
    art.className = "featured-game-art tone-" + game.slug;
    art.setAttribute("aria-hidden", "true");

    const indexLabel = document.createElement("span");
    indexLabel.className = "featured-game-index";
    indexLabel.textContent = String(index + 1).padStart(2, "0");
    art.append(indexLabel);

    if (game.cover) {
      const logo = document.createElement("img");
      logo.className = "featured-game-logo";
      logo.src = game.cover;
      logo.alt = "";
      logo.loading = "lazy";
      logo.decoding = "async";
      art.append(logo);
    } else {
      const emoji = document.createElement("span");
      emoji.className = "featured-game-emoji";
      emoji.textContent = game.emoji || "🎮";
      art.append(emoji);
    }

    const details = document.createElement("span");
    details.className = "featured-game-details";
    const name = document.createElement("span");
    name.className = "featured-game-name";
    name.textContent = game.name;
    const action = document.createElement("span");
    action.className = "featured-game-action";
    action.textContent = t("games.cta") + " ↗";
    details.append(name, action);
    button.append(art, details);
    button.addEventListener("click", () => {
      gameSelect.value = game.slug;
      fillPackages();
      setActiveTab("games");
    });
    return button;
  }));
}

function supportText(key) {
  return t("support." + key);
}

function showSupportGuest() {
  document.querySelector("#support-guest-state").classList.remove("hidden");
  document.querySelector("#support-member-state").classList.add("hidden");
}

function renderSupportTickets(tickets) {
  const list = document.querySelector("#miniapp-support-tickets");
  const empty = document.querySelector("#miniapp-support-empty");
  list.replaceChildren();
  empty.classList.toggle("hidden", tickets.length > 0);
  for (const ticket of tickets) {
    const card = document.createElement("article");
    card.className = "account-card space-y-3";
    const heading = document.createElement("div");
    heading.className = "flex flex-wrap items-center justify-between gap-2";
    const subject = document.createElement("strong");
    subject.className = "font-bold";
    subject.textContent = ticket.subject;
    const status = document.createElement("span");
    status.className = "demo-pill";
    status.textContent = t("support.status." + ticket.status);
    heading.append(subject, status);
    card.append(heading);
    for (const message of ticket.messages || []) {
      const bubble = document.createElement("div");
      bubble.className = "rounded-xl bg-paper p-3 space-y-1";
      const author = document.createElement("p");
      author.className = "text-xs font-bold text-muted";
      author.textContent = message.role === "operator" ? t("support.operator") : t("support.customer");
      const body = document.createElement("p");
      body.className = "whitespace-pre-wrap text-sm";
      body.textContent = message.message;
      const time = document.createElement("time");
      time.className = "text-xs text-muted";
      time.textContent = formatOrderDate(message.created_at);
      time.dateTime = message.created_at || "";
      bubble.append(author, body, time);
      card.append(bubble);
    }
    if (ticket.status !== "closed") {
      const form = document.createElement("form");
      form.className = "space-y-2 border-t border-line/70 pt-3";
      const reply = document.createElement("textarea");
      reply.className = "input min-h-20";
      reply.required = true;
      reply.maxLength = 3000;
      reply.placeholder = t("support.replyPlaceholder");
      reply.setAttribute("aria-label", t("support.reply"));
      const send = document.createElement("button");
      send.type = "submit";
      send.className = "miniapp-secondary-button w-full";
      send.textContent = t("support.reply");
      form.append(reply, send);
      form.addEventListener("submit", async event => {
        event.preventDefault();
        if (!reply.value.trim()) return;
        send.disabled = true;
        try {
          const response = await fetch("/api/miniapp/support/tickets/" + encodeURIComponent(ticket.id) + "/messages", {
            method: "POST",
            headers: { "Content-Type": "application/json", Authorization: "tma " + currentInitData },
            credentials: "same-origin",
            cache: "no-store",
            body: JSON.stringify({ message: reply.value.trim() })
          });
          const data = await response.json().catch(() => ({}));
          if (!response.ok) throw new Error(data.detail || t("support.sendError"));
          document.querySelector("#miniapp-support-status").textContent = t("support.replySent");
          await loadSupport(currentInitData);
        } catch (error) {
          document.querySelector("#miniapp-support-status").textContent = error.message || t("support.sendError");
          send.disabled = false;
        }
      });
      card.append(form);
    }
    list.append(card);
  }
}

async function loadSupport(initData) {
  const member = document.querySelector("#support-member-state");
  const guest = document.querySelector("#support-guest-state");
  const list = document.querySelector("#miniapp-support-tickets");
  const empty = document.querySelector("#miniapp-support-empty");
  const refresh = document.querySelector("#miniapp-support-refresh");
  if (!initData || !miniappAccountRegistered) {
    showSupportGuest();
    return;
  }
  guest.classList.add("hidden");
  member.classList.remove("hidden");
  list.replaceChildren();
  empty.classList.add("hidden");
  const status = document.querySelector("#miniapp-support-status");
  status.textContent = t("support.loading");
  if (refresh) refresh.disabled = true;
  try {
    const response = await fetch("/api/miniapp/support/tickets", {
      headers: { Authorization: "tma " + initData },
      credentials: "same-origin",
      cache: "no-store"
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || t("support.loadError"));
    renderSupportTickets(Array.isArray(data.tickets) ? data.tickets : []);
    status.textContent = "";
  } catch (error) {
    status.textContent = error.message || t("support.loadError");
  } finally {
    if (refresh) refresh.disabled = false;
  }
}

async function submitSupportTicket(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const status = document.querySelector("#miniapp-support-status");
  const submit = document.querySelector("#miniapp-support-submit");
  const subject = document.querySelector("#miniapp-support-subject").value.trim();
  const message = document.querySelector("#miniapp-support-message").value.trim();
  const orderNumber = document.querySelector("#miniapp-support-order").value.trim();
  if (subject.length < 3 || message.length < 10) {
    status.textContent = t("support.sendError");
    return;
  }
  submit.disabled = true;
  submit.textContent = t("support.sending");
  try {
    const response = await fetch("/api/miniapp/support/tickets", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: "tma " + currentInitData },
      credentials: "same-origin",
      cache: "no-store",
      body: JSON.stringify({ subject, message, order_number: orderNumber || null })
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || t("support.sendError"));
    form.reset();
    status.textContent = t("support.sent");
    await loadSupport(currentInitData);
  } catch (error) {
    status.textContent = error.message || t("support.sendError");
  } finally {
    submit.disabled = false;
    submit.textContent = t("support.send");
  }
}

function showOrdersMessage(titleKey, bodyKey) {
  const message = document.querySelector("#orders-message");
  const list = document.querySelector("#orders-list");
  message.hidden = false;
  list.hidden = true;
  document.querySelector("[data-orders-message-title]").textContent = t(titleKey);
  document.querySelector("[data-orders-message-body]").textContent = t(bodyKey);
}

function formatOrderDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat(language === "en" ? "en-US" : language === "ru" ? "ru-RU" : "uz-UZ", {
    dateStyle: "medium",
    timeStyle: "short"
  }).format(date);
}

function renderMiniappOrder(order) {
  const card = document.createElement("article");
  card.className = "account-card space-y-3";
  const header = document.createElement("div");
  header.className = "flex flex-wrap items-center justify-between gap-2";
  const number = document.createElement("strong");
  number.className = "text-sm font-extrabold";
  number.textContent = t("orders.number") + " " + order.order_number;
  const status = document.createElement("span");
  status.className = "demo-pill";
  status.textContent = t("orders.status." + order.status);
  header.append(number, status);
  const product = document.createElement("p");
  product.className = "font-bold";
  product.textContent = order.game + " · " + order.package;
  const total = document.createElement("p");
  total.className = "font-display text-lg font-extrabold";
  total.textContent = money(order.total_uzs);
  const created = document.createElement("p");
  created.className = "text-xs text-muted";
  created.textContent = t("orders.created") + ": " + formatOrderDate(order.created_at);
  card.append(header, product, total, created);

  if (Array.isArray(order.timeline) && order.timeline.length) {
    const details = document.createElement("details");
    details.className = "border-t border-line/70 pt-3";
    const summary = document.createElement("summary");
    summary.className = "cursor-pointer text-sm font-semibold";
    summary.textContent = t("orders.timeline");
    const list = document.createElement("ol");
    list.className = "mt-3 space-y-2 border-l border-line pl-4";
    for (const event of order.timeline) {
      const item = document.createElement("li");
      item.className = "space-y-1";
      const label = document.createElement("p");
      label.className = "text-sm font-semibold";
      label.textContent = t(event.type === "created" ? "orders.event.created" : "orders.event.changed");
      const eventStatus = document.createElement("p");
      eventStatus.className = "text-xs text-muted";
      eventStatus.textContent = t("orders.status." + (event.to_status || ""));
      const time = document.createElement("time");
      time.className = "text-xs text-muted";
      time.textContent = formatOrderDate(event.at);
      time.dateTime = event.at || "";
      item.append(label, eventStatus, time);
      list.append(item);
    }
    details.append(summary, list);
    card.append(details);
  }
  return card;
}

async function loadOrders(initData) {
  const refresh = document.querySelector("#orders-refresh");
  refresh.disabled = true;
  showOrdersMessage("orders.loadingTitle", "orders.loadingText");
  if (!initData) {
    showOrdersMessage("orders.connectTitle", "orders.connectText");
    refresh.disabled = false;
    return;
  }
  try {
    const response = await fetch("/api/miniapp/orders", {
      headers: { Authorization: "tma " + initData },
      credentials: "same-origin",
      cache: "no-store"
    });
    if (!response.ok) throw new Error("Order history unavailable");
    const data = await response.json();
    if (!data.registered) {
      showOrdersMessage("orders.connectTitle", "orders.connectText");
      return;
    }
    const list = document.querySelector("#orders-list");
    const message = document.querySelector("#orders-message");
    if (!Array.isArray(data.orders) || !data.orders.length) {
      showOrdersMessage("orders.emptyTitle", "orders.emptyText");
      return;
    }
    list.replaceChildren(...data.orders.map(renderMiniappOrder));
    message.hidden = true;
    list.hidden = false;
  } catch {
    showOrdersMessage("orders.errorTitle", "orders.errorText");
  } finally {
    refresh.disabled = false;
  }
}

async function loadAccount() {
  const status = document.querySelector("#account-status");
  const wallet = document.querySelector("#wallet-panel");
  const help = document.querySelector("#account-help");
  const title = document.querySelector("#account-title");
  const profileName = document.querySelector("#profile-name");
  const profileStatus = document.querySelector("#profile-status");
  status.textContent = t("account.checking");

  const initData = window.Telegram?.WebApp?.initData || "";
  currentInitData = initData;
  miniappAccountRegistered = false;
  if (!initData) {
    status.textContent = t("account.open");
    help.textContent = t("account.register");
    showOrdersMessage("orders.connectTitle", "orders.connectText");
    return;
  }

  try {
    const response = await fetch("/api/miniapp/account", {
      headers: { Authorization: "tma " + initData },
      credentials: "same-origin",
      cache: "no-store"
    });
    if (response.status === 401) {
      status.textContent = t("account.error");
      profileStatus.textContent = t("account.error");
      showOrdersMessage("orders.errorTitle", "orders.errorText");
      return;
    }
    if (!response.ok) throw new Error("Account verification unavailable");
    const account = await response.json();

    if (!account.registered) {
      status.textContent = t("account.unregistered");
      help.textContent = account.message || t("account.register");
      profileStatus.textContent = t("account.unregistered");
      showOrdersMessage("orders.connectTitle", "orders.connectText");
      return;
    }

    miniappAccountRegistered = true;
    updateDemoOrderButton();
    const firstName = account.first_name || "player";
    title.textContent = firstName;
    profileName.textContent = firstName;
    status.textContent = t("account.verified").replace("{name}", firstName);
    profileStatus.textContent = t("account.verified").replace("{name}", firstName);
    document.querySelector("#wallet-balance").textContent = money(account.demo_wallet.balance_uzs);
    wallet.classList.remove("hidden");
    help.textContent = account.demo_wallet.label;
    await loadOrders(initData);
    await loadSupport(initData);
  } catch {
    status.textContent = t("account.error");
    profileStatus.textContent = t("account.error");
    showOrdersMessage("orders.errorTitle", "orders.errorText");
    miniappAccountRegistered = false;
    updateDemoOrderButton();
    showSupportGuest();
  }
}

function renderOrderPreview() {
  if (!catalog) return;
  const game = catalog.games.find(item => item.slug === gameSelect.value);
  const pack = game?.packages.find(item => item.id === packageSelect.value);
  if (!game || !pack) return;

  const fields = collectAccountFields(true);
  result.replaceChildren();

  const heading = document.createElement("h2");
  heading.className = "mb-3 font-display text-lg font-bold";
  heading.textContent = "✦ " + t("common.order");

  const details = document.createElement("p");
  details.className = "mb-2 text-sm text-muted";
  details.textContent = game.name + " · " + pack.name + " · " + fields.display.join(" · ");

  const total = document.createElement("p");
  total.className = "mb-3 font-display text-lg font-bold";
  total.textContent = t("common.total") + ": " + money(pack.price_uzs);

  const note = document.createElement("p");
  note.className = "text-sm leading-6 text-muted";
  note.textContent = t("common.done");

  result.append(heading, details, total, note);
  result.classList.remove("hidden");
}

async function saveDemoOrder() {
  const status = document.querySelector("#demo-order-status");
  const button = document.querySelector("#save-demo-order-button");
  const game = catalog?.games.find(item => item.slug === gameSelect.value);
  const pack = game?.packages.find(item => item.id === packageSelect.value);
  if (!miniappAccountRegistered || !currentInitData) {
    status.textContent = t("common.loginRequired");
    return;
  }
  if (!game || !pack) return;
  const fields = collectAccountFields(false);
  if (fields.missing) {
    status.textContent = t("common.fieldsRequired");
    fields.missing.focus();
    return;
  }
  button.disabled = true;
  button.textContent = t("common.savingDemo");
  status.textContent = "";
  try {
    const response = await fetch("/api/miniapp/demo/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: "tma " + currentInitData },
      credentials: "same-origin",
      cache: "no-store",
      body: JSON.stringify({
        game: game.slug,
        package_id: pack.id,
        account: fields.account,
        contact: { phone: null, email: null },
        payment_method: "demo",
        promo_code: null,
        language
      })
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || t("common.demoOrderError"));
    status.textContent = data.message || t("common.demoOrderError");
    result.replaceChildren();
    const heading = document.createElement("h2");
    heading.className = "font-display text-lg font-bold";
    heading.textContent = t("common.order") + " " + data.order_number;
    const total = document.createElement("p");
    total.className = "mt-2 font-display text-lg font-extrabold";
    total.textContent = money(data.total_uzs);
    const note = document.createElement("p");
    note.className = "mt-2 text-sm leading-6 text-muted";
    note.textContent = data.message;
    result.append(heading, total, note);
    result.classList.remove("hidden");
    await loadOrders(currentInitData);
    setActiveTab("orders");
  } catch (error) {
    status.textContent = error.message || t("common.demoOrderError");
  } finally {
    button.textContent = t("common.saveDemo");
    updateDemoOrderButton();
  }
}


applyTranslations();
document.querySelector("#orders-refresh").addEventListener("click", () => loadOrders(window.Telegram?.WebApp?.initData || ""));
document.querySelector("#miniapp-support-refresh").addEventListener("click", () => loadSupport(currentInitData));
document.querySelector("#miniapp-support-form").addEventListener("submit", submitSupportTicket);
gameSelect.addEventListener("change", fillPackages);
document.querySelector("#preview-button").addEventListener("click", renderOrderPreview);
document.querySelector("#save-demo-order-button").addEventListener("click", saveDemoOrder);

fetch("/static/data/demo-catalog.json")
  .then(response => {
    if (!response.ok) throw new Error("Catalog unavailable");
    return response.json();
  })
  .then(data => {
    catalog = data;
    gameSelect.replaceChildren(...catalog.games.map(game => {
      const option = document.createElement("option");
      option.value = game.slug;
      option.textContent = game.emoji + " " + game.name;
      return option;
    }));
    fillPackages();
    renderFeaturedGames();
  })
  .catch(() => {
    document.querySelector("#demo-banner").textContent = t("catalog.error");
    featuredGames.replaceChildren();
  });

const tg = window.Telegram?.WebApp;
if (tg) {
  tg.ready();
  tg.expand();
  tg.setHeaderColor?.(document.documentElement.classList.contains("dark") ? "#11101b" : "#f4f6fb");
  tg.setBackgroundColor?.(document.documentElement.classList.contains("dark") ? "#11101b" : "#f4f6fb");
  tg.onEvent?.("themeChanged", () => {
    let hasSavedTheme = false;
    try { hasSavedTheme = Boolean(localStorage.getItem("game-topup-theme")); } catch { /* Continue with Telegram theme. */ }
    if (!hasSavedTheme) {
      const nextTheme = tg.colorScheme === "light" ? "light" : "dark";
      window.GameTopUpTheme?.apply(nextTheme);
    }
  });
}
loadAccount();
