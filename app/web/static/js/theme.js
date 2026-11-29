// One small, shared theme controller for the storefront and Telegram Mini App.
(() => {
  const STORAGE_KEY = "game-topup-theme";
  const root = document.documentElement;
  const labels = {
    uz: { light: "Yorug‘ rejim", dark: "Tungi rejim" },
    ru: { light: "Светлая тема", dark: "Тёмная тема" },
    en: { light: "Light mode", dark: "Dark mode" }
  };

  function readSavedTheme() {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved === "light" || saved === "dark") return saved;
    } catch { /* Storage can be unavailable in private browsing. */ }
    return window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function applyTheme(theme, save = false) {
    const isDark = theme === "dark";
    root.classList.toggle("dark", isDark);
    root.dataset.theme = theme;
    root.style.colorScheme = theme;

    const language = (root.lang || "en").slice(0, 2);
    const copy = labels[language] || labels.en;
    document.querySelectorAll("[data-theme-toggle]").forEach(button => {
      const nextLabel = isDark ? copy.light : copy.dark;
      button.textContent = (isDark ? "☀ " : "☾ ") + nextLabel;
      button.setAttribute("aria-label", isDark
        ? (language === "uz" ? "Yorug‘ rejimga o‘tish" : language === "ru" ? "Переключить на светлую тему" : "Switch to light mode")
        : (language === "uz" ? "Tungi rejimga o‘tish" : language === "ru" ? "Переключить на тёмную тему" : "Switch to dark mode"));
      button.setAttribute("aria-pressed", String(isDark));
    });

    if (save) {
      try { localStorage.setItem(STORAGE_KEY, theme); } catch { /* Theme still works for this visit. */ }
    }
  }

  applyTheme(readSavedTheme());
  document.addEventListener("DOMContentLoaded", () => applyTheme(root.dataset.theme), { once: true });
  document.addEventListener("click", event => {
    const button = event.target.closest("[data-theme-toggle]");
    if (!button) return;
    applyTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
  });
})();
