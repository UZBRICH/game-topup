import { formatUzs } from "./format.js";

function node(tag, className, value) {
  const item = document.createElement(tag);
  if (className) item.className = className;
  if (value !== undefined) item.textContent = value;
  return item;
}

export function initAdminDashboard() {
  const root = document.querySelector("[data-admin-dashboard]");
  if (!root) return;
  const list = root.querySelector("[data-admin-orders]");
  const status = root.querySelector("[data-admin-status]");
  const labels = {
    demo_created: root.dataset.statusCreated,
    demo_reviewing: root.dataset.statusReviewing,
    demo_completed: root.dataset.statusCompleted,
    demo_cancelled: root.dataset.statusCancelled,
  };
  const options = Object.keys(labels);

  const load = async () => {
    const response = await fetch("/api/admin/orders", { credentials: "same-origin", cache: "no-store" });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(response.status === 401 || response.status === 403 ? "Operator access required. Sign in with the owner Telegram account." : root.dataset.loadError);
    list.replaceChildren();
    if (!data.orders.length) {
      list.append(node("p", "text-muted", root.dataset.empty));
      return;
    }
    for (const order of data.orders) {
      const card = node("article", "rounded-2xl border border-line bg-surface p-5 space-y-3");
      const heading = node("div", "flex flex-wrap justify-between gap-2");
      heading.append(node("strong", "font-bold", order.order_number));
      heading.append(node("span", "text-sm text-muted", new Date(order.created_at).toLocaleString()));
      card.append(heading);
      card.append(node("p", "font-semibold", order.game + " · " + order.package));
      card.append(node("p", "text-sm text-muted", formatUzs(order.total_uzs, "UZS") + " · " + (order.phone || order.email || "No contact")));
      card.append(node("p", "text-sm", "Game account: " + Object.entries(order.account || {}).map(([k, v]) => k + ": " + v).join(" · ")));
      card.append(node("p", "text-xs text-muted", "Customer account: " + (order.user_id || "Guest / legacy order")));
      const controls = node("div", "flex flex-wrap items-center gap-3");
      const select = node("select", "input min-w-44");
      select.setAttribute("aria-label", "Order status");
      for (const value of options) {
        const option = node("option", "", labels[value]);
        option.value = value;
        select.append(option);
      }
      select.value = options.includes(order.status) ? order.status : "demo_created";
      const save = node("button", "btn btn-secondary", "Save status");
      save.type = "button";
      save.addEventListener("click", async () => {
        save.disabled = true;
        status.textContent = "";
        try {
          const update = await fetch("/api/admin/orders/" + encodeURIComponent(order.order_number) + "/status", {
            method: "PATCH",
            credentials: "same-origin",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: select.value }),
          });
          const result = await update.json().catch(() => ({}));
          if (!update.ok) throw new Error(result.detail || root.dataset.saveError);
          status.textContent = root.dataset.saved + " · " + result.order_number;
          await load();
        } catch (error) {
          status.textContent = error.message || root.dataset.saveError;
        } finally {
          save.disabled = false;
        }
      });
      controls.append(select, save);
      card.append(controls);
      card.append(node("p", "text-xs text-muted", "DEMO ONLY — no real payment, refund or supplier action is available."));
      list.append(card);
    }
  };

  load().catch((error) => { status.textContent = error.message || root.dataset.loadError; });
}
