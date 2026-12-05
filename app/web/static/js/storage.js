/** Remembers the package picked on a game page until checkout. Display data only. */
const KEY = "topup.selection";

export function saveSelection(selection) {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(selection));
  } catch {
    /* storage unavailable (private mode): checkout will show the empty state */
  }
}

export function loadSelection() {
  try {
    const value = JSON.parse(sessionStorage.getItem(KEY) ?? "null");
    const isText = (x) => typeof x === "string" && x.length > 0 && x.length < 200;
    if (
      value &&
      isText(value.game) &&
      isText(value.gameName) &&
      isText(value.packageId) &&
      isText(value.packageName) &&
      Number.isSafeInteger(value.priceUzs) &&
      value.priceUzs > 0 &&
      value.account &&
      typeof value.account === "object"
    ) {
      return value;
    }
  } catch {
    /* corrupt or missing */
  }
  return null;
}

export function clearSelection() {
  try {
    sessionStorage.removeItem(KEY);
  } catch {
    /* storage unavailable */
  }
}
