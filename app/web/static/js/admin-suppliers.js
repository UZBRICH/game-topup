function node(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = String(text);
  return element;
}
function metric(label, value) {
  const card = node("article", "rounded-2xl border border-line bg-surface p-4");
  card.append(node("p", "text-xs font-semibold text-muted", label));
  card.append(node("p", "mt-2 font-display text-2xl font-bold", value));
  return card;
}
export function initAdminSuppliers() {
  const root = document.querySelector("[data-admin-suppliers]");
  if (!root) return;
  const metrics = root.querySelector("[data-suppliers-metrics]");
  const list = root.querySelector("[data-suppliers-list]");
  const status = root.querySelector("[data-suppliers-status]");
  const refresh = root.querySelector("[data-suppliers-refresh]");
  const render = (data) => {
    metrics.replaceChildren(
      metric(root.dataset.mappings, data.suppliers.reduce((sum, supplier) => sum + supplier.mapping_count, 0)),
      metric(root.dataset.active, data.active_supplier_count),
      metric(root.dataset.supplierCount, data.supplier_count),
    );
    list.replaceChildren();
    if (!data.suppliers.length) {
      list.append(node("p", "text-sm text-muted", root.dataset.empty));
      return;
    }
    for (const supplier of data.suppliers) {
      const card = node("article", "rounded-2xl border border-line bg-surface p-5 space-y-3");
      const heading = node("div", "flex flex-wrap items-center justify-between gap-2");
      heading.append(node("h2", "font-semibold", supplier.name));
      heading.append(node("span", "text-xs font-semibold text-muted",
        supplier.is_active ? root.dataset.active : root.dataset.inactive));
      card.append(heading);
      card.append(node("p", "text-xs text-muted", supplier.code + " · " +
        supplier.active_mapping_count + "/" + supplier.mapping_count + " " + root.dataset.mappings));
      if (!supplier.mappings.length) card.append(node("p", "text-sm text-muted", root.dataset.empty));
      for (const mapping of supplier.mappings) {
        const row = node("div", "rounded-xl border border-line p-3 space-y-1");
        row.append(node("p", "text-sm font-medium", mapping.product_name));
        row.append(node("p", "text-xs text-muted",
          root.dataset.game + ": " + mapping.game_slug + " · " + root.dataset.sku + ": " + mapping.supplier_sku));
        row.append(node("p", "text-xs text-muted",
          root.dataset.cost + ": " + Number(mapping.cost_uzs).toLocaleString() + " UZS"));
        row.append(node("p", "text-xs font-semibold",
          mapping.queue_eligible ? root.dataset.eligible : root.dataset.notEligible));
        card.append(row);
      }
      list.append(card);
    }
  };
  const load = async () => {
    refresh.disabled = true;
    status.textContent = "";
    try {
      const response = await fetch("/api/admin/suppliers/readiness", {
        credentials: "same-origin", cache: "no-store",
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || root.dataset.loadError);
      render(data);
    } catch (error) {
      status.textContent = error.message || root.dataset.loadError;
    } finally { refresh.disabled = false; }
  };
  refresh.addEventListener("click", load);
  load();
}
