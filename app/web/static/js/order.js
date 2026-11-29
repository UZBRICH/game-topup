import { validateForm, clearError } from "./forms.js";
import { saveSelection } from "./storage.js";

/** Game page: package selection, game account fields, hand-off to checkout. */
export function initOrder() {
  const form = document.querySelector("[data-order-form]");
  if (!form) return;
  const radios = [...form.querySelectorAll('input[name="package"]')];
  const summaryPackage = form.querySelector("[data-summary-package]");
  const summaryPrice = form.querySelector("[data-summary-price]");
  const button = form.querySelector("[data-continue]");
  const packageError = form.querySelector("[data-package-error]");
  const noPackage = summaryPackage.textContent;
  const noPrice = summaryPrice.textContent;
  const selected = () => radios.find((radio) => radio.checked);

  const update = () => {
    const radio = selected();
    summaryPackage.textContent = radio ? radio.dataset.packageName : noPackage;
    summaryPrice.textContent = radio ? radio.dataset.priceLabel : noPrice;
    button.disabled = !radio;
    if (packageError) packageError.hidden = true;
  };
  for (const radio of radios) radio.addEventListener("change", update);
  for (const input of form.querySelectorAll("[data-field] input")) {
    input.addEventListener("input", () => clearError(input));
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const radio = selected();
    if (!radio) {
      if (packageError) {
        packageError.textContent = form.dataset.msgPackage;
        packageError.hidden = false;
      }
      return;
    }
    const invalid = validateForm(form);
    if (invalid.length) {
      invalid[0].focus();
      return;
    }
    const account = {};
    for (const input of form.querySelectorAll("[data-field] input")) account[input.name] = input.value;
    saveSelection({
      game: form.dataset.game,
      gameName: form.dataset.gameName,
      packageId: radio.value,
      packageName: radio.dataset.packageName,
      priceUzs: Number(radio.dataset.price),
      account,
    });
    window.location.assign(form.dataset.checkoutUrl);
  });
}
