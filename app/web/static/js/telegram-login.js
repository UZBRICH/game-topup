import { initTelegramLogin, initAccountSession } from "./telegram-login.js";

export function initTelegramLogin() {
  const root = document.querySelector("[data-telegram-login]");
  if (!root) return;

  const startButton = root.querySelector("[data-login-start]");
  const openLink = root.querySelector("[data-login-open]");
  const codeForm = root.querySelector("[data-login-code-form]");
  const codeInput = root.querySelector("[data-login-code]");
  const status = root.querySelector("[data-login-status]");
  let challenge = "";

  const message = (key) => root.dataset[key] || "";
  const showStatus = (value, isError = false) => {
    status.textContent = value;
    status.dataset.state = isError ? "error" : "success";
  };

  startButton.addEventListener("click", async () => {
    startButton.disabled = true;
    showStatus(message("starting"));
    try {
      const response = await fetch("/api/auth/telegram/start", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: "{}",
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || message("startError"));
      challenge = data.challenge;
      openLink.href = data.bot_url;
      openLink.hidden = false;
      codeForm.hidden = false;
      codeInput.focus();
      showStatus(message("sent"));
    } catch (error) {
      showStatus(error.message || message("startError"), true);
    } finally {
      startButton.disabled = false;
    }
  });

  codeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const code = codeInput.value.replace(/\D/g, "").slice(0, 6);
    if (!challenge || code.length !== 6) {
      showStatus(message("invalidCode"), true);
      codeInput.focus();
      return;
    }
    const submit = codeForm.querySelector("button[type=submit]");
    submit.disabled = true;
    showStatus(message("verifying"));
    try {
      const response = await fetch("/api/auth/telegram/verify", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ challenge, code }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || message("verifyError"));
      showStatus(message("success"));
      window.location.assign(data.redirect_url || `/${document.documentElement.lang}/account`);
    } catch (error) {
      showStatus(error.message || message("verifyError"), true);
    } finally {
      submit.disabled = false;
    }
  });
}

export function initAccountSession() {
  const panel = document.querySelector("[data-account-session]");
  if (!panel) return;
  const guest = document.querySelector("[data-account-guest]");
  const status = panel.querySelector("[data-account-session-status]");
  const logout = panel.querySelector("[data-account-logout]");

  fetch("/api/auth/me", { credentials: "same-origin", cache: "no-store" })
    .then((response) => response.json())
    .then((account) => {
      if (!account.authenticated) return;
      panel.hidden = false;
      if (guest) guest.hidden = true;
      status.textContent = panel.dataset.signedIn;
    })
    .catch(() => {});

  logout?.addEventListener("click", async () => {
    logout.disabled = true;
    try {
      await fetch("/api/auth/logout", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: "{}",
      });
      window.location.reload();
    } finally {
      logout.disabled = false;
    }
  });
}
