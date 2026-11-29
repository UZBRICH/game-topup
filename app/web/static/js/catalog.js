/** Client-side search and genre filter for the game grid. All games are in the HTML already. */
export function initCatalog() {
  const root = document.querySelector("[data-catalog]");
  if (!root) return;
  const search = root.querySelector("[data-search]");
  const chips = [...root.querySelectorAll("[data-filter]")];
  const cards = [...root.querySelectorAll("[data-game-card]")];
  const count = root.querySelector("[data-count]");
  const empty = root.querySelector("[data-empty]");
  let genre = "";

  const apply = () => {
    const query = search.value.trim().toLowerCase();
    let shown = 0;
    for (const card of cards) {
      const match =
        (!genre || card.dataset.genre === genre) && (!query || card.dataset.name.includes(query));
      card.hidden = !match;
      if (match) shown += 1;
    }
    count.textContent = count.dataset.template.replace("{count}", String(shown));
    empty.hidden = shown !== 0;
  };

  search.addEventListener("input", apply);
  for (const chip of chips) {
    chip.addEventListener("click", () => {
      genre = chip.dataset.filter;
      for (const other of chips) other.setAttribute("aria-pressed", String(other === chip));
      apply();
    });
  }
  apply();
}
