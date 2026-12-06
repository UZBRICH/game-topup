function make(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

export function initAdminCatalog() {
  const root = document.querySelector("[data-admin-catalog]");
  if (!root) return;
  const list = root.querySelector("[data-catalog-admin-list]");
  const status = root.querySelector("[data-catalog-admin-status]");
  const refresh = root.querySelector("[data-catalog-refresh]");

  const render = (packages) => {
    list.replaceChildren();
    if (!packages.length) {
      list.append(make("p", "text-muted", root.dataset.loadError));
      return;
    }
    for (const pkg of packages) {
      const card = make("article", "rounded-2xl border border-line bg-surface p-4 space-y-3");
      card.append(make("p", "text-xs font-semibold text-muted", pkg.game_name));
      card.append(make("h2", "font-semibold", pkg.package_name));
      const meta = make("p", "text-xs text-muted",
        root.dataset.original + ": " + Number(pkg.base_price_uzs).toLocaleString());
      card.append(meta);
      const form = make("form", "flex flex-wrap items-end gap-2");
      const label = make("label", "field min-w-36 flex-1");
      label.append(make("span", "field-label", root.dataset.priceLabel));
      const input = make("input", "input");
      input.type = "number"; input.min = "1"; input.max = "1000000000000";
      input.step = "1"; input.required = true; input.value = String(pkg.price_uzs);
      label.append(input);
      const save = make("button", "btn btn-secondary", root.dataset.save);
      save.type = "submit";
      form.append(label, save);
      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const price = Number(input.value);
        if (!Number.isSafeInteger(price) || price <= 0) {
          status.textContent = root.dataset.saveError;
          return;
        }
        save.disabled = true;
        try {
          const response = await fetch(
            "/api/admin/catalog/packages/" + encodeURIComponent(pkg.game_slug) + "/" + encodeURIComponent(pkg.package_id),
            { method: "PATCH", credentials: "same-origin",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ price_uzs: price }) },
          );
          const data = await response.json().catch(() => ({}));
          if (!response.ok) throw new Error(data.detail || root.dataset.saveError);
          status.textContent = root.dataset.saved;
          await load();
        } catch (error) {
          status.textContent = error.message || root.dataset.saveError;
          save.disabled = false;
        }
      });
      card.append(form);
      if (pkg.is_override) card.append(make("p", "text-xs text-muted", root.dataset.override));
      list.append(card);
    }
  };

  const load = async () => {
    refresh.disabled = true;
    status.textContent = "";
    try {
      const response = await fetch("/api/admin/catalog/packages", { credentials: "same-origin", cache: "no-store" });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || root.dataset.loadError);
      render(Array.isArray(data.packages) ? data.packages : []);
    } catch (error) { status.textContent = error.message || root.dataset.loadError; }
    finally { refresh.disabled = false; }
  };
  refresh.addEventListener("click", load);
  load();
}
