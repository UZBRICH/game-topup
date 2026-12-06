import { formatUzs } from "./format.js";

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function formatDate(value, language) {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat(language || "uz", { dateStyle: "medium" }).format(date);
}

function renderTimeline(events, labels, timelineLabels) {
  if (!Array.isArray(events) || !events.length) return null;
  const copy = {
    title: timelineLabels.title || "Order activity",
    created: timelineLabels.created || "Order created",
    statusChanged: timelineLabels.statusChanged || "Status updated",
    transition: timelineLabels.transition || "{from} → {to}",
  };
  const details = element("details", "rounded-xl border border-line p-3");
  details.append(element("summary", "cursor-pointer text-sm font-semibold", copy.title));
  const list = element("ol", "mt-3 space-y-3 border-l border-line pl-4");
  for (const event of events) {
    const item = element("li", "space-y-1");
    item.append(element("p", "text-sm font-semibold", event.type === "created" ? copy.created : copy.statusChanged));
    if (event.to_status) {
      const from = labels[event.from_status] || event.from_status || "";
      const to = labels[event.to_status] || event.to_status;
      const transition = event.from_status
        ? copy.transition.replace("{from}", from).replace("{to}", to)
        : to;
      item.append(element("p", "text-sm text-muted", transition));
    }
    if (event.at) {
      const time = element("time", "text-xs text-muted", new Date(event.at).toLocaleString());
      time.dateTime = event.at;
      item.append(time);
    }
    list.append(item);
  }
  details.append(list);
  return details;
}

function renderOrder(order, history) {
  const card = element("article", "rounded-2xl border border-line bg-surface p-5 space-y-3");
  const top = element("div", "flex flex-wrap items-center justify-between gap-2");
  top.append(element("strong", "font-bold", order.order_number));
  top.append(element("span", "inline-flex rounded-full bg-paper px-3 py-1 text-xs font-semibold",
    history.dataset["status" + order.status.replace("demo_", "").replace(/^./, c => c.toUpperCase())] || order.status));
  card.append(top);
  card.append(element("p", "font-semibold", order.game + " · " + order.package));
  card.append(element("p", "text-sm text-muted", formatUzs(order.total_uzs, history.dataset.currencyUnit || "UZS")));
  if (order.account && Object.keys(order.account).length) {
    card.append(element("p", "text-sm text-muted", Object.entries(order.account).map(([key, value]) => key + ": " + value).join(" · ")));
  }
  const created = element("time", "text-xs text-muted", formatDate(order.created_at, document.documentElement.lang));
  created.dateTime = order.created_at;
  card.append(created);
  const actions = element("div", "flex flex-wrap items-center gap-3");
  const copy = element("button", "text-sm font-semibold underline", history.dataset.copyLabel || "Copy order number");
  copy.type = "button";
  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(order.order_number);
      copy.textContent = history.dataset.copiedLabel || "Copied";
    } catch {
      copy.textContent = history.dataset.copyError || "Copy unavailable";
    }
  });
  actions.append(copy);
  const support = element("a", "text-sm font-semibold underline", " ");
  support.href = history.dataset.supportUrl || "/";
  support.textContent = history.dataset.supportLabel || "Get support";
  actions.append(support);
  card.append(actions);
  card.append(element("p", "text-xs text-muted", history.dataset.demoNote || ""));
  const timelineLabels = {
    title: history.dataset.timelineTitle,
    created: history.dataset.timelineCreated,
    statusChanged: history.dataset.timelineStatusChanged,
    transition: history.dataset.timelineTransition,
  };
  const timeline = renderTimeline(order.timeline, {
    demo_created: history.dataset.statusCreated,
    demo_reviewing: history.dataset.statusReviewing,
    demo_completed: history.dataset.statusCompleted,
    demo_cancelled: history.dataset.statusCancelled,
  }, timelineLabels);
  if (timeline) card.append(timeline);
  return card;
}

export function initAccountArea() {
  const root = document.querySelector("[data-account-area]");
  if (!root) return;
  const sessionPanel = root.querySelector("[data-account-session]");
  const guestPanel = root.querySelector("[data-account-guest]");
  const history = root.querySelector("[data-order-history]");
  const errorPanel = root.querySelector("[data-account-error]");
  const retry = root.querySelector("[data-account-retry]");
  const refresh = root.querySelector("[data-account-refresh]");
  const language = document.documentElement.lang || "uz";

  const showError = () => {
    if (errorPanel) errorPanel.hidden = false;
    if (guestPanel) guestPanel.hidden = true;
    if (history) history.hidden = true;
  };

  async function loadOrders() {
    if (!history) return;
    const list = history.querySelector("[data-order-items]");
    const empty = history.querySelector("[data-order-empty]");
    if (refresh) refresh.disabled = true;
    try {
      const response = await fetch("/api/account/orders", { credentials: "same-origin", cache: "no-store" });
      if (!response.ok) throw new Error("Could not load orders");
      const data = await response.json();
      list.replaceChildren(...data.orders.map(order => renderOrder(order, history)));
      empty.hidden = data.orders.length > 0;
      if (errorPanel) errorPanel.hidden = true;
      history.hidden = false;
    } catch {
      showError();
    } finally {
      if (refresh) refresh.disabled = false;
    }
  }

  async function loadAccount() {
    if (retry) retry.disabled = true;
    if (errorPanel) errorPanel.hidden = true;
    try {
      const response = await fetch("/api/auth/me", { credentials: "same-origin", cache: "no-store" });
      if (!response.ok) throw new Error("Could not load account");
      const account = await response.json();
      if (!account.authenticated) {
        if (sessionPanel) sessionPanel.hidden = true;
        if (guestPanel) guestPanel.hidden = false;
        if (history) history.hidden = true;
        return;
      }
      if (guestPanel) guestPanel.hidden = true;
      if (sessionPanel) {
        sessionPanel.hidden = false;
        const put = (key, value) => {
          const target = sessionPanel.querySelector("[data-account-" + key + "]");
          if (target) target.textContent = value || "—";
        };
        put("phone", account.phone_number);
        put("telegram", account.telegram_username ? "@" + account.telegram_username : "—");
        put("role", account.role === "operator" ? sessionPanel.dataset.operatorRole : sessionPanel.dataset.customerRole);
        put("member-since", formatDate(account.member_since, language));
        const languageCode = (account.preferred_language || "uz").toLowerCase();
        const languageLabel = sessionPanel.dataset["language" + languageCode.charAt(0).toUpperCase() + languageCode.slice(1)];
        put("language", languageLabel || account.preferred_language || "—");
        const adminLink = sessionPanel.querySelector("[data-account-admin]");
        if (adminLink) adminLink.hidden = account.role !== "operator";
      }
      await loadOrders();
    } catch {
      showError();
    } finally {
      if (retry) retry.disabled = false;
    }
  }

  retry?.addEventListener("click", loadAccount);
  refresh?.addEventListener("click", loadOrders);
  const logout = root.querySelector("[data-account-logout]");
  logout?.addEventListener("click", async () => {
    logout.disabled = true;
    try {
      const response = await fetch("/api/auth/logout", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: "{}",
      });
      if (!response.ok) throw new Error("Sign out failed");
      window.location.reload();
    } catch {
      logout.disabled = false;
    }
  });

  loadAccount();
}
