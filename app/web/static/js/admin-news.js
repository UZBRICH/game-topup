function node(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

export function initAdminNews() {
  const root = document.querySelector("[data-admin-news]");
  if (!root) return;
  const form = root.querySelector("[data-news-form]");
  const list = root.querySelector("[data-news-admin-list]");
  const status = root.querySelector("[data-news-admin-status]");
  const formStatus = root.querySelector("[data-news-form-status]");
  const idInput = form.querySelector("[data-news-id]");
  const fields = [...form.querySelectorAll("[data-field]")];
  const value = (name) => form.querySelector('[data-field="' + name + '"]')?.value ?? "";
  const set = (name, v) => { const el = form.querySelector('[data-field="' + name + '"]'); if (el) el.type === "checkbox" ? el.checked = Boolean(v) : el.value = v ?? ""; };
  const reset = () => { form.reset(); idInput.value = ""; formStatus.textContent = ""; };
  const payload = () => {
    const result = {};
    for (const field of fields) {
      const key = field.dataset.field;
      result[key] = field.type === "checkbox" ? field.checked : field.value.trim();
    }
    for (const key of ["game_slug", "cover_image_url", "publish_at"]) result[key] = result[key] || null;
    if (result.publish_at) result.publish_at = new Date(result.publish_at).toISOString();
    return result;
  };
  const edit = (article) => {
    idInput.value = article.id;
    for (const field of fields) {
      const key = field.dataset.field;
      set(key, article[key] ?? (key === "game_slug" || key === "cover_image_url" || key === "publish_at" ? "" : undefined));
    }
    if (article.publish_at) set("publish_at", new Date(article.publish_at).toISOString().slice(0, 16));
    form.scrollIntoView({behavior: "smooth", block: "start"});
  };
  const request = async (url, options = {}) => {
    const response = await fetch(url, {credentials: "same-origin", cache: "no-store", ...options});
    const data = response.status === 204 ? {} : await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || root.dataset.saveError);
    return data;
  };
  const load = async () => {
    status.textContent = "";
    try {
      const data = await request("/api/admin/news");
      list.replaceChildren();
      for (const article of data.articles || []) {
        const card = node("article", "flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-line bg-surface p-4");
        const info = node("div", "min-w-0 flex-1 space-y-1");
        info.append(node("p", "text-xs font-semibold uppercase text-muted", article.category.replaceAll("_", " ")));
        info.append(node("h3", "font-semibold", article.title_uz));
        info.append(node("p", "text-xs text-muted", article.slug + " · " + (article.status === "published" ? root.dataset.published : root.dataset.draft)));
        const actions = node("div", "flex flex-wrap gap-2");
        const editButton = node("button", "btn btn-secondary", "Edit"); editButton.type = "button"; editButton.addEventListener("click", () => edit(article));
        actions.append(editButton);
        if (article.status === "published") {
          const announce = node("button", "btn btn-secondary", root.dataset.announce); announce.type = "button";
          announce.addEventListener("click", async () => {
            announce.disabled = true;
            try { await request("/api/admin/news/" + article.id + "/announce", {method: "POST"}); status.textContent = root.dataset.announced; }
            catch (error) { status.textContent = error.message; }
            finally { announce.disabled = false; }
          });
          actions.append(announce);
        }
        const remove = node("button", "btn btn-secondary", "Delete"); remove.type = "button";
        remove.addEventListener("click", async () => {
          if (!window.confirm(root.dataset.deleteConfirm)) return;
          remove.disabled = true;
          try { await request("/api/admin/news/" + article.id, {method: "DELETE"}); await load(); }
          catch (error) { status.textContent = error.message; remove.disabled = false; }
        });
        actions.append(remove); card.append(info, actions); list.append(card);
      }
      if (!list.children.length) list.append(node("p", "text-sm text-muted", root.dataset.loadError));
    } catch (error) { status.textContent = error.message || root.dataset.loadError; }
  };
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    formStatus.textContent = "";
    const save = form.querySelector("[data-news-save]");
    save.disabled = true;
    try {
      const data = payload();
      const id = idInput.value;
      await request(id ? "/api/admin/news/" + id : "/api/admin/news", {
        method: id ? "PATCH" : "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data),
      });
      formStatus.textContent = root.dataset.saved;
      reset(); await load();
    } catch (error) { formStatus.textContent = error.message || root.dataset.saveError; }
    finally { save.disabled = false; }
  });
  root.querySelector("[data-news-reset]").addEventListener("click", reset);
  root.querySelector("[data-news-refresh]").addEventListener("click", load);
  load();
}
