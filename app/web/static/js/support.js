function make(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

export function initSupport() {
  const root = document.querySelector("[data-support-app]");
  if (!root) return;
  const guest = root.querySelector("[data-support-guest]");
  const member = root.querySelector("[data-support-member]");
  const form = root.querySelector("[data-support-form]");
  const list = root.querySelector("[data-support-tickets]");
  const empty = root.querySelector("[data-support-empty]");
  const status = root.querySelector("[data-support-status]");
  const loadError = root.querySelector("[data-support-error]");
  const submit = root.querySelector("[data-support-submit]");
  const labels = {
    open: root.dataset.statusOpen, in_progress: root.dataset.statusInProgress,
    waiting_customer: root.dataset.statusWaitingCustomer, closed: root.dataset.statusClosed,
  };

  const render = (tickets) => {
    list.replaceChildren();
    empty.hidden = tickets.length > 0;
    for (const ticket of tickets) {
      const card = make("article", "rounded-2xl border border-line bg-surface p-5 space-y-3");
      const head = make("div", "flex flex-wrap items-center justify-between gap-2");
      head.append(make("strong", "font-semibold", ticket.subject));
      head.append(make("span", "rounded-full bg-paper px-3 py-1 text-xs", labels[ticket.status] || ticket.status));
      card.append(head, make("time", "text-xs text-muted", new Date(ticket.created_at).toLocaleString()));
      for (const message of ticket.messages || []) {
        const bubble = make("div", "rounded-xl bg-paper p-3 space-y-1");
        bubble.append(make("p", "text-xs font-semibold text-muted",
          message.role === "operator" ? root.dataset.operator : root.dataset.customer));
        bubble.append(make("p", "whitespace-pre-wrap text-sm", message.message));
        bubble.append(make("time", "text-xs text-muted", new Date(message.created_at).toLocaleString()));
        card.append(bubble);
      }
      if (ticket.status !== "closed") {
        const replyForm = make("form", "space-y-2");
        const reply = make("textarea", "input min-h-20");
        reply.name = "message"; reply.required = true; reply.maxLength = 3000;
        reply.setAttribute("aria-label", root.dataset.reply);
        const send = make("button", "btn btn-secondary", root.dataset.reply);
        send.type = "submit";
        replyForm.append(reply, send);
        replyForm.addEventListener("submit", async (event) => {
          event.preventDefault();
          if (!reply.value.trim()) return;
          send.disabled = true;
          try {
            const response = await fetch("/api/support/tickets/" + encodeURIComponent(ticket.id) + "/messages", {
              method: "POST", credentials: "same-origin",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ message: reply.value.trim() }),
            });
            const data = await response.json().catch(() => ({}));
            if (!response.ok) throw new Error(data.detail || root.dataset.sendError);
            await load();
          } catch (error) {
            status.textContent = error.message || root.dataset.sendError;
            send.disabled = false;
          }
        });
        card.append(replyForm);
      }
      list.append(card);
    }
  };

  const load = async () => {
    const response = await fetch("/api/support/tickets", { credentials: "same-origin", cache: "no-store" });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || root.dataset.loadError);
    render(Array.isArray(data.tickets) ? data.tickets : []);
  };

  fetch("/api/auth/me", { credentials: "same-origin", cache: "no-store" })
    .then(async (response) => {
      if (!response.ok) throw new Error(root.dataset.loadError);
      return response.json();
    })
    .then(async (account) => {
      if (!account.authenticated) { guest.hidden = false; return; }
      member.hidden = false;
      try {
        await load();
      } catch {
        loadError.textContent = root.dataset.loadError;
        loadError.hidden = false;
      }
    })
    .catch(() => {
      guest.hidden = true;
      member.hidden = true;
      loadError.textContent = root.dataset.loadError;
      loadError.hidden = false;
    });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    status.textContent = "";
    const subject = form.elements.subject.value.trim();
    const message = form.elements.message.value.trim();
    if (subject.length < 3 || message.length < 10) {
      status.textContent = root.dataset.sendError;
      return;
    }
    submit.disabled = true;
    try {
      const response = await fetch("/api/support/tickets", {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          subject, message,
          order_number: form.elements.order_number.value.trim() || null,
        }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || root.dataset.sendError);
      form.reset();
      status.textContent = root.dataset.sent;
      await load();
    } catch (error) {
      status.textContent = error.message || root.dataset.sendError;
    } finally { submit.disabled = false; }
  });
}
