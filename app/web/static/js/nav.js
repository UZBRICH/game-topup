export function initNav() {
  const toggle = document.querySelector("[data-nav-toggle]");
  const panel = document.querySelector("[data-nav-panel]");
  if (!toggle || !panel) return;
  const label = toggle.querySelector("[data-nav-label]");
  const iconOpen = toggle.querySelector("[data-nav-icon-open]");
  const iconClose = toggle.querySelector("[data-nav-icon-close]");

  const setOpen = (open) => {
    toggle.setAttribute("aria-expanded", String(open));
    panel.toggleAttribute("data-open", open);
    label.textContent = open ? toggle.dataset.labelClose : toggle.dataset.labelOpen;
    iconOpen.hidden = open;
    iconClose.hidden = !open;
  };

  toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
      setOpen(false);
      toggle.focus();
    }
  });
}
