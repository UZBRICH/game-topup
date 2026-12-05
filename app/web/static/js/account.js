import { formatUzs } from "./format.js";

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function renderTimeline(events, labels, timelineLabels) {
  const details = element("details", "rounded-xl border border-line p-3");
  details.append(element("summary", "cursor-pointer text-sm font-semibold", timelineLabels.title));
  const list = element("ol", "mt-3 space-y-3 border-l border-line pl-4");
  for (const event of events || []) {
    const item = element("li", "space-y-1");
    item.append(element("p", "text-sm font-semibold",
      event.type === "created" ? timelineLabels.created : timelineLabels.statusChanged));
    if (event.to_status) {
      const from = labels[event.from_status] || event.from_status || "";
      const to = labels[event.to_status] || event.to_status;
      const transition = event.from_status
        ? timelineLabels.transition.replace("{from}", from).replace("{to}", to)
        : to;
      item.append(element("p", "text-sm text-muted", transition));
    }
    if (event.at) item.append(element("time", "text-xs text-muted", new Date(event.at).toLocaleString()));
    list.append(item);
  }
  details.append(list);
  return details;
}

function renderOrder(order, currencyUnit, labels, demoNote, timelineLabels) {
  const card = element("article", "rounded-2xl border border-line bg-surface p-5 space-y-3");
  const top = element("div", "flex flex-wrap items-center justify-between gap-2");
  top.append(element("strong", "font-bold", order.order_number));
  top.append(element("span", "inline-flex rounded-full bg-paper px-3 py-1 text-xs font-semibold", labels[order.status] || order.status));
  card.append(top);
  card.append(element("p", "font-semibold", order.game + " · " + order.package));
  card.append(element("p", "text-sm text-muted", formatUzs(order.total_uzs, currencyUnit)));
  if (order.account && Object.keys(order.account).length) {
    card.append(element("p", "text-sm text-muted", Object.entries(order.account).map(([k, v]) => k + ": " + v).join(" · ")));
  }
  card.append(element("p", "text-xs text-muted", new Date(order.created_at).toLocaleString()));
  card.append(element("p", "text-xs text-muted", demoNote));
  card.append(renderTimeline(order.timeline, labels, timelineLabels));
  return card;
}

export function initAccountArea() {
  const sessionPanel = document.querySelector("[data-account-session]");
  const guestPanel = document.querySelector("[data-account-guest]");
  const history = document.querySelector("[data-order-history]");
  if (!sessionPanel && !history) return;

  fetch("/api/auth/me", { credentials: "same-origin", cache: "no-store" })
    .then((response) => response.json())
    .then(async (account) => {
      if (!account.authenticated) {
        if (guestPanel) guestPanel.hidden = false;
        if (history) history.hidden = true;
        return;
      }
      if (sessionPanel) {
        sessionPanel.hidden = false;
        if (guestPanel) guestPanel.hidden = true;
        const put = (key, value) => {
          const target = sessionPanel.querySelector("[data-account-" + key + "]");
          if (target) target.textContent = value || "—";
        };
        put("phone", account.phone_number);
        put("telegram", account.telegram_username ? "@" + account.telegram_username : "—");
        put("role", account.role === "operator" ? sessionPanel.dataset.operatorRole : sessionPanel.dataset.customerRole);
        const adminLink = sessionPanel.querySelector("[data-account-admin]");
        if (adminLink) adminLink.hidden = account.role !== "operator";
      }
      if (history) {
        history.hidden = false;
        const list = history.querySelector("[data-order-items]");
        const empty = history.querySelector("[data-order-empty]");
        const response = await fetch("/api/account/orders", { credentials: "same-origin", cache: "no-store" });
        if (!response.ok) throw new Error("Could not load your orders");
        const data = await response.json();
        const labels = {
          demo_created: history.dataset.statusCreated,
          demo_reviewing: history.dataset.statusReviewing,
          demo_completed: history.dataset.statusCompleted,
          demo_cancelled: history.dataset.statusCancelled,
        };
        const timelineLabels = {
          title: history.dataset.timelineTitle,
          created: history.dataset.timelineCreated,
          statusChanged: history.dataset.timelineStatusChanged,
          transition: history.dataset.timelineTransition,
        };
        list.replaceChildren();
        for (const order of data.orders) {
          list.append(renderOrder(order, history.dataset.currencyUnit || "UZS", labels, history.dataset.demoNote, timelineLabels));
        }
        empty.hidden = data.orders.length > 0;
      }
    })
    .catch(() => {
      if (guestPanel) guestPanel.hidden = false;
      if (history) history.hidden = true;
    });

  const logout = document.querySelector("[data-account-logout]");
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
