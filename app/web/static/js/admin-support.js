function make(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

export function initAdminSupport() {
  const root = document.querySelector("[data-admin-support]");
  if (!root) return;
  const list = root.querySelector("[data-support-admin-list]");
  const status = root.querySelector("[data-support-admin-status]");
  const refresh = root.querySelector("[data-support-refresh]");
  const labels = {
    open: root.dataset.statusOpen, in_progress: root.dataset.statusInProgress,
    waiting_customer: root.dataset.statusWaitingCustomer, closed: root.dataset.statusClosed,
  };
  const load = async () => {
    refresh.disabled = true;
    status.textContent = "";
    try {
      const response = await fetch("/api/admin/support/tickets", { credentials: "same-origin", cache: "no-store" });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || root.dataset.loadError);
      render(Array.isArray(data.tickets) ? data.tickets : []);
    } catch (error) { status.textContent = error.message || root.dataset.loadError; }
    finally { refresh.disabled = false; }
  };
  const render = (tickets) => {
    list.replaceChildren();
    if (!tickets.length) {
      list.append(make("p", "rounded-xl border border-dashed border-line p-8 text-center text-muted", root.dataset.empty));
      return;
    }
    for (const ticket of tickets) {
      const card = make("article", "rounded-2xl border border-line bg-surface p-5 space-y-4");
      const head = make("div", "flex flex-wrap items-center justify-between gap-2");
      head.append(make("strong", "font-semibold", ticket.subject));
      head.append(make("time", "text-xs text-muted", new Date(ticket.created_at).toLocaleString()));
      card.append(head, make("p", "text-xs text-muted", "Customer ID: " + ticket.user_id));
      for (const message of ticket.messages || []) {
        const bubble = make("div", "rounded-xl bg-paper p-3 space-y-1");
        bubble.append(make("p", "text-xs font-semibold text-muted",
          message.role === "operator" ? root.dataset.operator : root.dataset.customer));
        bubble.append(make("p", "whitespace-pre-wrap text-sm", message.message));
        bubble.append(make("time", "text-xs text-muted", new Date(message.created_at).toLocaleString()));
        card.append(bubble);
      }
      const controls = make("div", "flex flex-wrap items-center gap-2");
      const select = make("select", "input max-w-56");
      select.setAttribute("aria-label", root.dataset.saveStatus);
      for (const value of Object.keys(labels)) {
        const option = make("option", "", labels[value]); option.value = value; select.append(option);
      }
      select.value = ticket.status;
      const save = make("button", "btn btn-secondary", root.dataset.saveStatus);
      save.type = "button"; save.disabled = select.value === ticket.status;
      select.addEventListener("change", () => { save.disabled = select.value === ticket.status; });
      save.addEventListener("click", async () => {
        save.disabled = true;
        try {
          const response = await fetch("/api/admin/support/tickets/" + encodeURIComponent(ticket.id) + "/status", {
            method: "PATCH", credentials: "same-origin",
            headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status: select.value }),
          });
          const data = await response.json().catch(() => ({}));
          if (!response.ok) throw new Error(data.detail || root.dataset.saveError);
          await load();
        } catch (error) { status.textContent = error.message || root.dataset.saveError; save.disabled = false; }
      });
      controls.append(select, save); card.append(controls);

      if (ticket.status !== "closed") {
        const form = make("form", "space-y-2");
        const textarea = make("textarea", "input min-h-24");
        textarea.name = "message"; textarea.required = true; textarea.maxLength = 3000;
        textarea.setAttribute("aria-label", root.dataset.reply);
        const send = make("button", "btn btn-primary", root.dataset.reply); send.type = "submit";
        form.append(textarea, send);
        form.addEventListener("submit", async (event) => {
          event.preventDefault();
          if (!textarea.value.trim()) return;
          send.disabled = true;
          try {
            const response = await fetch("/api/admin/support/tickets/" + encodeURIComponent(ticket.id) + "/messages", {
              method: "POST", credentials: "same-origin",
              headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: textarea.value.trim() }),
            });
            const data = await response.json().catch(() => ({}));
            if (!response.ok) throw new Error(data.detail || root.dataset.saveError);
            status.textContent = root.dataset.sent; await load();
          } catch (error) { status.textContent = error.message || root.dataset.saveError; send.disabled = false; }
        });
        card.append(form);
      }
      list.append(card);
    }
  };
  refresh.addEventListener("click", load);
  load();
}
