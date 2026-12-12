import { formatUzs } from "./format.js";

function node(tag, className, value) {
  const item = document.createElement(tag);
  if (className) item.className = className;
  if (value !== undefined) item.textContent = value;
  return item;
}

function renderTimeline(events, labels, timelineLabels) {
  const details = node("details", "rounded-xl border border-line p-3");
  details.append(node("summary", "cursor-pointer text-sm font-semibold", timelineLabels.title));
  const list = node("ol", "mt-3 space-y-3 border-l border-line pl-4");
  for (const event of events || []) {
    const item = node("li", "space-y-1");
    item.append(node("p", "text-sm font-semibold",
      event.type === "created" ? timelineLabels.created : timelineLabels.statusChanged));
    if (event.to_status) {
      const from = labels[event.from_status] || event.from_status || "";
      const to = labels[event.to_status] || event.to_status;
      const transition = event.from_status
        ? timelineLabels.transition.replace("{from}", from).replace("{to}", to)
        : to;
      item.append(node("p", "text-sm text-muted", transition));
    }
    if (event.at) item.append(node("time", "text-xs text-muted", new Date(event.at).toLocaleString()));
    list.append(item);
  }
  details.append(list);
  return details;
}

function metric(label, value) {
  const card = node("div", "rounded-2xl border border-line bg-surface p-4");
  card.append(node("p", "text-xs font-semibold text-muted", label));
  card.append(node("p", "mt-2 font-display text-2xl font-bold", String(value)));
  return card;
}

export function initAdminDashboard() {
  const root = document.querySelector("[data-admin-dashboard]");
  if (!root) return;
  const list = root.querySelector("[data-admin-orders]");
  const status = root.querySelector("[data-admin-status]");
  const count = root.querySelector("[data-admin-count]");
  const metrics = root.querySelector("[data-admin-metrics]");
  const search = root.querySelector("[data-admin-search]");
  const filter = root.querySelector("[data-admin-filter]");
  const refresh = root.querySelector("[data-admin-refresh]");
  const previous = root.querySelector("[data-admin-previous]");
  const next = root.querySelector("[data-admin-next]");
  const pageLabel = root.querySelector("[data-admin-page]");
  const pageSize = 50;
  const labels = {
    demo_created: root.dataset.statusCreated,
    demo_reviewing: root.dataset.statusReviewing,
    demo_completed: root.dataset.statusCompleted,
    demo_cancelled: root.dataset.statusCancelled,
  };
  const transitions = {
    demo_created: ["demo_reviewing", "demo_cancelled"],
    demo_reviewing: ["demo_completed", "demo_cancelled"],
    demo_completed: [],
    demo_cancelled: [],
  };
  let orders = [];
  let total = 0;
  let totalAll = 0;
  let statusCounts = {};
  let offset = 0;
  let loading = false;
  let searchTimer;

  const render = () => {
    metrics.replaceChildren(
      metric(root.dataset.totalLabel, totalAll),
      metric(root.dataset.newLabel, statusCounts.demo_created || 0),
      metric(root.dataset.reviewingLabel, statusCounts.demo_reviewing || 0),
      metric(root.dataset.completedLabel, statusCounts.demo_completed || 0),
    );
    count.textContent = root.dataset.showing
      .replace("{visible}", String(orders.length))
      .replace("{page}", String(orders.length))
      .replace("{total}", String(total));
    const pages = Math.max(1, Math.ceil(total / pageSize));
    pageLabel.textContent = root.dataset.page
      .replace("{page}", String(Math.min(pages, Math.floor(offset / pageSize) + 1)))
      .replace("{pages}", String(pages));
    previous.disabled = offset <= 0 || loading;
    next.disabled = offset + orders.length >= total || loading;
    list.replaceChildren();
    if (!orders.length) {
      const hasQuery = search.value.trim() || filter.value;
      list.append(node("p", "rounded-xl border border-dashed border-line p-8 text-center text-muted",
        hasQuery ? root.dataset.noMatch : root.dataset.empty));
      return;
    }

    for (const order of orders) {
      const card = node("article", "rounded-2xl border border-line bg-surface p-5 space-y-3");
      const heading = node("div", "flex flex-wrap items-center justify-between gap-2");
      heading.append(node("strong", "font-bold", order.order_number));
      heading.append(node("span", "text-xs font-semibold rounded-full bg-paper px-3 py-1", labels[order.status] || order.status));
      card.append(heading);
      card.append(node("p", "font-semibold", order.game + " · " + order.package));
      card.append(node("p", "text-sm text-muted", formatUzs(order.total_uzs, "UZS") + " · " + new Date(order.created_at).toLocaleString()));
      card.append(node("p", "text-sm text-muted", (order.phone || order.email || "—") + " · " + (order.user_id ? root.dataset.customer : root.dataset.guest)));
      const accountValues = Object.entries(order.account || {}).map(([key, value]) => key + ": " + value).join(" · ");
      if (accountValues) card.append(node("p", "text-sm", root.dataset.gameAccount + ": " + accountValues));

      const controls = node("div", "flex flex-wrap items-center gap-3");
      const select = node("select", "input min-w-44");
      select.setAttribute("aria-label", root.dataset.orderStatus);
      const allowedStatuses = [order.status, ...(transitions[order.status] || [])];
      for (const value of allowedStatuses) {
        const option = node("option", "", labels[value]);
        option.value = value;
        select.append(option);
      }
      select.value = allowedStatuses.includes(order.status) ? order.status : "demo_created";
      const save = node("button", "btn btn-secondary", root.dataset.save);
      save.type = "button";
      save.disabled = select.value === order.status;
      select.addEventListener("change", () => { save.disabled = select.value === order.status; });
      save.addEventListener("click", async () => {
        save.disabled = true;
        status.textContent = "";
        try {
          const update = await fetch("/api/admin/orders/" + encodeURIComponent(order.order_number) + "/status", {
            method: "PATCH", credentials: "same-origin",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: select.value }),
          });
          const result = await update.json().catch(() => ({}));
          if (!update.ok) throw new Error(result.detail || root.dataset.saveError);
          status.textContent = root.dataset.saved + " · " + result.order_number;
          await load();
        } catch (error) {
          status.textContent = error.message || root.dataset.saveError;
          save.disabled = false;
        }
      });
      controls.append(select, save);
      card.append(controls);
      card.append(renderTimeline(order.timeline, labels, {
        title: root.dataset.timelineTitle,
        created: root.dataset.timelineCreated,
        statusChanged: root.dataset.timelineStatusChanged,
        transition: root.dataset.timelineTransition,
      }));
      card.append(node("p", "text-xs text-muted", root.dataset.demoNotice));
      list.append(card);
    }
  };

  const load = async () => {
    if (loading) return;
    loading = true;
    refresh.disabled = true;
    previous.disabled = true;
    next.disabled = true;
    status.textContent = "";
    try {
      const params = new URLSearchParams({
        limit: String(pageSize),
        offset: String(offset),
        q: search.value.trim(),
      });
      if (filter.value) params.set("status", filter.value);
      const response = await fetch("/api/admin/orders?" + params.toString(), {
        credentials: "same-origin", cache: "no-store",
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(response.status === 401 || response.status === 403 ? root.dataset.accessError : root.dataset.loadError);
      }
      orders = Array.isArray(data.orders) ? data.orders : [];
      total = Number(data.total) || 0;
      totalAll = Number(data.total_all) || 0;
      statusCounts = data.status_counts || {};
      render();
    } catch (error) {
      status.textContent = error.message || root.dataset.loadError;
    } finally {
      loading = false;
      refresh.disabled = false;
      previous.disabled = offset <= 0;
      next.disabled = offset + orders.length >= total;
    }
  };

  search.addEventListener("input", () => {
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(() => { offset = 0; load(); }, 250);
  });
  filter.addEventListener("change", () => { offset = 0; load(); });
  refresh.addEventListener("click", load);
  previous.addEventListener("click", () => { offset = Math.max(0, offset - pageSize); load(); });
  next.addEventListener("click", () => { if (offset + pageSize < total) { offset += pageSize; load(); } });
  load();
}
