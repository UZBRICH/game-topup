function node(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

function metric(label, value) {
  const card = node("article", "rounded-2xl border border-line bg-surface p-4");
  card.append(node("p", "text-xs font-semibold text-muted", label));
  card.append(node("p", "mt-2 font-display text-2xl font-bold", String(value)));
  return card;
}

function renderRows(target, rows, labelKey, countKey, emptyLabel) {
  target.replaceChildren();
  if (!rows.length) {
    target.append(node("p", "text-sm text-muted", emptyLabel));
    return;
  }
  const list = node("ul", "divide-y divide-line");
  for (const row of rows) {
    const item = node("li", "flex items-center justify-between gap-3 py-2 text-sm");
    item.append(node("span", "font-medium", row[labelKey]));
    item.append(node("span", "tabular-nums text-muted", String(row[countKey])));
    list.append(item);
  }
  target.append(list);
}

export function initAdminAnalytics() {
  const root = document.querySelector("[data-admin-analytics]");
  if (!root) return;
  const metrics = root.querySelector("[data-analytics-metrics]");
  const games = root.querySelector("[data-analytics-games]");
  const statuses = root.querySelector("[data-analytics-statuses]");
  const daily = root.querySelector("[data-analytics-daily]");
  const status = root.querySelector("[data-analytics-status]");
  const refresh = root.querySelector("[data-analytics-refresh]");

  const load = async () => {
    refresh.disabled = true;
    status.textContent = "";
    try {
      const response = await fetch("/api/admin/analytics", { credentials: "same-origin", cache: "no-store" });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || root.dataset.loadError);
      metrics.replaceChildren(
        metric(root.dataset.total, data.total_orders),
        metric(root.dataset.recent, data.recent_orders),
        metric(root.dataset.value, Number(data.sample_order_value_uzs).toLocaleString() + " UZS"),
        metric(root.dataset.customers, data.registered_customers),
        metric(root.dataset.guests, data.guest_orders),
      );
      renderRows(games, data.games || [], "name", "orders", root.dataset.noData);
      renderRows(statuses, (data.statuses || []).map((row) => ({
        name: row.status.replaceAll("_", " "), orders: row.orders,
      })), "name", "orders", root.dataset.noData);
      renderRows(daily, (data.daily || []).map((row) => ({
        name: row.date, orders: row.orders,
      })), "name", "orders", root.dataset.noData);
    } catch (error) { status.textContent = error.message || root.dataset.loadError; }
    finally { refresh.disabled = false; }
  };
  refresh.addEventListener("click", load);
  load();
}
