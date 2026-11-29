// Shared theme preference for the storefront and Telegram Mini App.
(() => {
  const key = "game-topup-theme";
  const stored = (() => { try { return localStorage.getItem(key); } catch { return null; } })();
  const preferred = stored === "light" || stored === "dark"
    ? stored
    : (window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light");

  function apply(theme) {
    document.documentElement.classList.toggle("dark", theme === "dark");
    document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
    document.querySelectorAll("[data-theme-toggle]").forEach(button => {
      button.setAttribute("aria-pressed", String(theme === "dark"));
      button.textContent = theme === "dark" ? "☀️ Light mode" : "🌙 Dark mode";
    });
  }

  apply(preferred);
  document.addEventListener("DOMContentLoaded", () => apply(preferred), { once: true });
  document.addEventListener("click", event => {
    const button = event.target.closest("[data-theme-toggle]");
    if (!button) return;
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.setItem(key, next); } catch { /* Private browsing may disable storage. */ }
    apply(next);
  });
})();
