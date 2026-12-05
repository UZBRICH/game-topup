// Shared theme controller for the public storefront and Telegram Mini App.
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
    } catch { /* Storage can be unavailable. */ }
    return "dark";
  }

  function applyTheme(theme, save = false) {
    const selected = theme === "light" ? "light" : "dark";
    const isDark = selected === "dark";
    root.classList.toggle("dark", isDark);
    root.dataset.theme = selected;
    root.style.colorScheme = selected;
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", isDark ? "#11101b" : "#f4f6fb");

    const language = (root.lang || "en").slice(0, 2);
    const copy = labels[language] || labels.en;
    document.querySelectorAll("[data-theme-toggle]").forEach(button => {
      const nextLabel = isDark ? copy.light : copy.dark;
      const label = isDark
        ? (language === "uz" ? "Yorug‘ rejimga o‘tish" : language === "ru" ? "Переключить на светлую тему" : "Switch to light mode")
        : (language === "uz" ? "Tungi rejimga o‘tish" : language === "ru" ? "Переключить на тёмную тему" : "Switch to dark mode");
      button.setAttribute("aria-label", label);
      button.setAttribute("aria-pressed", String(isDark));
      if (button.matches(".theme-toggle")) {
        button.innerHTML = isDark
          ? '<svg viewBox="0 0 24 24" class="size-5" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="4" stroke="currentColor" stroke-width="1.8"/><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
          : '<svg viewBox="0 0 24 24" class="size-5" fill="none" aria-hidden="true"><path d="M20.2 15.2A8.5 8.5 0 0 1 8.8 3.8 8.5 8.5 0 1 0 20.2 15.2Z" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
      } else {
        button.setAttribute("title", nextLabel);
      }
    });

    const tg = window.Telegram?.WebApp;
    if (tg) {
      const color = isDark ? "#11101b" : "#f4f6fb";
      tg.setHeaderColor?.(color);
      tg.setBackgroundColor?.(color);
    }

    if (save) {
      try { localStorage.setItem(STORAGE_KEY, selected); } catch { /* Current-page theme still works. */ }
    }
  }

  applyTheme(readSavedTheme());
  document.addEventListener("DOMContentLoaded", () => applyTheme(root.dataset.theme), { once: true });
  document.addEventListener("click", event => {
    const button = event.target.closest("[data-theme-toggle]");
    if (!button) return;
    applyTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
  });

  window.GameTopUpTheme = { apply: applyTheme };
})();
