/** Mirrors app.web.i18n.format_uzs: integer UZS with non-breaking thousands separators. */
export function formatUzs(amount, unit) {
  const grouped = String(Math.trunc(amount)).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0");
  return `${grouped}\u00a0${unit}`;
}
