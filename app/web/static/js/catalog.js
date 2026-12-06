/** Search, filter and sort the server-rendered game catalogue. */
export function initCatalog() {
  const root = document.querySelector("[data-catalog]");
  if (!root) return;
  const search = root.querySelector("[data-search]");
  const chips = [...root.querySelectorAll("[data-filter]")];
  const cards = [...root.querySelectorAll("[data-game-card]")];
  const grid = root.querySelector("[data-grid]");
  const sort = root.querySelector("[data-sort]");
  const reset = root.querySelector("[data-reset]");
  const count = root.querySelector("[data-count]");
  const empty = root.querySelector("[data-empty]");
  const originalIndex = new Map(cards.map((card, index) => [card, index]));
  let genre = "";

  const apply = () => {
    const query = search.value.trim().toLocaleLowerCase();
    let shown = 0;
    for (const card of cards) {
      const matchesGenre = !genre || card.dataset.genre === genre;
      const searchText = card.dataset.searchText || card.dataset.name || "";
      const matchesQuery = !query || searchText.toLocaleLowerCase().includes(query);
      const matches = matchesGenre && matchesQuery;
      card.hidden = !matches;
      if (matches) shown += 1;
    }
    const ordered = [...cards];
    if (sort.value === "name") {
      ordered.sort((a, b) => a.dataset.name.localeCompare(b.dataset.name));
    } else if (sort.value === "available") {
      ordered.sort((a, b) =>
        Number(b.dataset.available === "true") - Number(a.dataset.available === "true")
        || originalIndex.get(a) - originalIndex.get(b));
    } else {
      ordered.sort((a, b) => originalIndex.get(a) - originalIndex.get(b));
    }
    grid.append(...ordered);
    count.textContent = count.dataset.template.replace("{count}", String(shown));
    empty.hidden = shown !== 0;
  };

  search.addEventListener("input", apply);
  sort.addEventListener("change", apply);
  reset.addEventListener("click", () => {
    search.value = "";
    sort.value = "recommended";
    genre = "";
    for (const chip of chips) chip.setAttribute("aria-pressed", String(chip.dataset.filter === ""));
    apply();
    search.focus();
  });
  for (const chip of chips) {
    chip.addEventListener("click", () => {
      genre = chip.dataset.filter;
      for (const other of chips) other.setAttribute("aria-pressed", String(other === chip));
      apply();
    });
  }
  apply();
}
