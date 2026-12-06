function node(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

export function initNews() {
  const root = document.querySelector("[data-news-page]");
  if (!root) return;
  const list = root.querySelector("[data-news-list]");
  const search = root.querySelector("[data-news-search]");
  const category = root.querySelector("[data-news-category]");
  const more = root.querySelector("[data-news-more]");
  const status = root.querySelector("[data-news-status]");
  const lang = root.dataset.lang;
  let offset = 0;
  const limit = 9;
  let timer;

  const load = async (append = false) => {
    if (!append) offset = 0;
    status.textContent = "";
    const params = new URLSearchParams({lang, limit: String(limit), offset: String(offset)});
    if (search.value.trim()) params.set("q", search.value.trim());
    if (category.value) params.set("category", category.value);
    try {
      const response = await fetch("/api/news?" + params, {cache: "no-store"});
      const data = await response.json();
      if (!response.ok) throw new Error("Could not load news");
      if (!append) list.replaceChildren();
      for (const article of data.articles || []) {
        const card = node("article", "group overflow-hidden rounded-3xl border border-line bg-surface");
        if (article.cover_image_url) {
          const image = node("img", "aspect-video w-full object-cover transition duration-300 group-hover:scale-[1.02]");
          image.src = article.cover_image_url; image.alt = ""; image.loading = "lazy";
          card.append(image);
        } else card.append(node("div", "aspect-video bg-gradient-to-br from-brand/20 to-paper"));
        const body = node("div", "space-y-3 p-5");
        body.append(node("p", "eyebrow", article.category.replaceAll("_", " ")));
        const title = node("h2", "text-lg font-bold leading-snug", article.title);
        const link = node("a", "focus-ring rounded", article.title);
        link.href = "/" + lang + "/news/" + encodeURIComponent(article.slug);
        link.replaceChildren(title);
        body.append(link, node("p", "text-sm leading-6 text-muted", article.excerpt));
        if (article.published_at) body.append(node("time", "text-xs text-muted", new Date(article.published_at).toLocaleDateString()));
        card.append(body); list.append(card);
      }
      more.hidden = !data.has_more;
      if (!data.articles?.length && !append) status.textContent = "No news found.";
    } catch (error) { status.textContent = error.message || "Could not load news."; }
  };
  search.addEventListener("input", () => { window.clearTimeout(timer); timer = window.setTimeout(() => load(), 250); });
  category.addEventListener("change", () => load());
  more.addEventListener("click", () => { offset += limit; load(true); });
  load();
}
