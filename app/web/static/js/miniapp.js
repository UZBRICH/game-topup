const language = document.body.dataset.lang || "uz";
const copy = {
  uz: {title:"O‘yinni tanlang", package:"Paket", player:"O‘yinchi ID (namuna)", playerNote:"Faqat namuna ma’lumotidan foydalaning — ID hech qayerga yuborilmaydi.", preview:"Buyurtmani ko‘rish", demo:"DEMO — haqiqiy to‘lov yoki top-up mavjud emas", total:"Namunaviy narx", done:"Bu faqat namuna. Buyurtma yaratilmadi va to‘lov amalga oshirilmadi.", openFromTelegram:"Mini App’ni Telegram ichidagi bot tugmasi orqali oching.", accountError:"Akkauntni tekshirib bo‘lmadi. Mini App’ni bot ichidagi tugma orqali qayta oching."},
  ru: {title:"Выберите игру", package:"Пакет", player:"ID игрока (пример)", playerNote:"Используйте только пример — ID никуда не отправляется.", preview:"Предпросмотр заказа", demo:"ДЕМО — реальные платежи и пополнения отключены", total:"Примерная цена", done:"Это только пример. Заказ не создан, оплата не выполнялась.", openFromTelegram:"Откройте Mini App кнопкой внутри Telegram-бота.", accountError:"Не удалось проверить аккаунт. Повторно откройте Mini App кнопкой бота."},
  en: {title:"Choose a game", package:"Package", player:"Player ID (sample)", playerNote:"Use sample data only — your ID is not sent anywhere.", preview:"Preview order", demo:"DEMO — real payments and top-ups are disabled", total:"Sample price", done:"Preview only. No order was created and no payment was made.", openFromTelegram:"Open the Mini App using the button inside the Telegram bot.", accountError:"Could not verify your account. Reopen the Mini App using the bot button."}
};
const t = copy[language] || copy.uz;
const money = value => new Intl.NumberFormat(language === "en" ? "en-US" : language === "ru" ? "ru-RU" : "uz-UZ").format(value) + " UZS";
const gameSelect = document.querySelector("#game-select");
const packageSelect = document.querySelector("#package-select");
const result = document.querySelector("#preview-result");
let catalog;

function fillPackages() {
  const game = catalog.games.find(item => item.slug === gameSelect.value);
  packageSelect.replaceChildren(...game.packages.map(item => {
    const option = document.createElement("option");
    option.value = item.id;
    option.textContent = item.name + " — " + money(item.price_uzs) + " (DEMO)";
    return option;
  }));
  result.classList.add("hidden");
}

async function loadAccount() {
  const status = document.querySelector("#account-status");
  const wallet = document.querySelector("#wallet-panel");
  const help = document.querySelector("#account-help");
  const initData = window.Telegram?.WebApp?.initData || "";
  if (!initData) {
    status.textContent = t.openFromTelegram;
    return;
  }
  try {
    const response = await fetch("/api/miniapp/account", {
      headers: { Authorization: "tma " + initData },
      credentials: "same-origin",
      cache: "no-store"
    });
    if (response.status === 401) {
      status.textContent = t.accountError;
      return;
    }
    if (!response.ok) throw new Error("Account verification unavailable");
    const account = await response.json();
    if (!account.registered) {
      status.textContent = "Account not registered yet.";
      help.textContent = account.message || "Start the bot and share your own phone number.";
      return;
    }
    status.textContent = "✅ Phone verified. Welcome, " + (account.first_name || "player") + "!";
    document.querySelector("#wallet-balance").textContent = money(account.demo_wallet.balance_uzs);
    wallet.classList.remove("hidden");
    help.textContent = account.demo_wallet.label;
  } catch {
    status.textContent = t.accountError;
  }
}

document.querySelector("#demo-banner").textContent = t.demo;
document.querySelector("#game-label").textContent = t.title;
document.querySelector("#package-label").textContent = t.package;
document.querySelector("#player-label").textContent = t.player;
document.querySelector("#player-note").textContent = t.playerNote;
document.querySelector("#preview-button").textContent = t.preview;
gameSelect.setAttribute("aria-label", t.title);
packageSelect.setAttribute("aria-label", t.package);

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
  })
  .catch(() => {
    document.querySelector("#demo-banner").textContent = "Demo catalog could not be loaded. Please try again later.";
  });

gameSelect.addEventListener("change", fillPackages);
document.querySelector("#preview-button").addEventListener("click", () => {
  if (!catalog) return;
  const game = catalog.games.find(item => item.slug === gameSelect.value);
  const pack = game.packages.find(item => item.id === packageSelect.value);
  const player = document.querySelector("#player-id").value.trim() || "DEMO-PLAYER-123";
  result.replaceChildren();
  const heading = document.createElement("h2");
  heading.className = "mb-3 text-lg font-bold";
  heading.textContent = "🧾 DEMO ORDER";
  const details = document.createElement("p");
  details.className = "mb-2 text-sm";
  details.textContent = game.name + " · " + pack.name + " · " + player;
  const total = document.createElement("p");
  total.className = "mb-3 font-semibold";
  total.textContent = t.total + ": " + money(pack.price_uzs);
  const note = document.createElement("p");
  note.className = "text-sm text-muted";
  note.textContent = t.done;
  result.append(heading, details, total, note);
  result.classList.remove("hidden");
});

if (window.Telegram?.WebApp) {
  window.Telegram.WebApp.ready();
  window.Telegram.WebApp.expand();
}
loadAccount();
