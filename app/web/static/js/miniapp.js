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
  document.querySelector("#player-label").textContent = t("common.player");
  document.querySelector("#player-note").textContent = t("common.playerNote");
  document.querySelector("#preview-button").textContent = t("common.preview");
  gameSelect.setAttribute("aria-label", t("common.game"));
  packageSelect.setAttribute("aria-label", t("common.package"));
  document.querySelector("#player-id").setAttribute("aria-label", t("common.player"));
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
  const playerField = document.querySelector("#player-id").closest("div");
  playerField.hidden = !game.packages.length;
  document.querySelector("#player-id").disabled = !game.packages.length;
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

    const firstName = account.first_name || "player";
    title.textContent = firstName;
    profileName.textContent = firstName;
    status.textContent = t("account.verified").replace("{name}", firstName);
    profileStatus.textContent = t("account.verified").replace("{name}", firstName);
    document.querySelector("#wallet-balance").textContent = money(account.demo_wallet.balance_uzs);
    wallet.classList.remove("hidden");
    help.textContent = account.demo_wallet.label;
    await loadOrders(initData);
  } catch {
    status.textContent = t("account.error");
    profileStatus.textContent = t("account.error");
    showOrdersMessage("orders.errorTitle", "orders.errorText");
  }
}

function renderOrderPreview() {
  if (!catalog) return;
  const game = catalog.games.find(item => item.slug === gameSelect.value);
  const pack = game?.packages.find(item => item.id === packageSelect.value);
  if (!game || !pack) return;

  const player = document.querySelector("#player-id").value.trim() || "DEMO-PLAYER-123";
  result.replaceChildren();

  const heading = document.createElement("h2");
  heading.className = "mb-3 font-display text-lg font-bold";
  heading.textContent = "✦ " + t("common.order");

  const details = document.createElement("p");
  details.className = "mb-2 text-sm text-muted";
  details.textContent = game.name + " · " + pack.name + " · " + player;

  const total = document.createElement("p");
  total.className = "mb-3 font-display text-lg font-bold";
  total.textContent = t("common.total") + ": " + money(pack.price_uzs);

  const note = document.createElement("p");
  note.className = "text-sm leading-6 text-muted";
  note.textContent = t("common.done");

  result.append(heading, details, total, note);
  result.classList.remove("hidden");
}

applyTranslations();
document.querySelector("#orders-refresh").addEventListener("click", () => loadOrders(window.Telegram?.WebApp?.initData || ""));
gameSelect.addEventListener("change", fillPackages);
document.querySelector("#preview-button").addEventListener("click", renderOrderPreview);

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
