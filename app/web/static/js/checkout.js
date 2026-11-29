import { api, ContractNotAvailable } from "./api.js";
import { formatUzs } from "./format.js";
import { clearError, validateForm } from "./forms.js";
import { loadSelection } from "./storage.js";

/** Checkout: renders the remembered selection, validates guest details, never fakes a payment. */
export function initCheckout() {
  const form = document.querySelector("[data-checkout-form]");
  if (!form) return;
  const selection = loadSelection();
  const empty = form.querySelector("[data-summary-empty]");
  const filled = form.querySelector("[data-summary-filled]");
  const status = form.querySelector("[data-status]");
  const paymentError = form.querySelector("[data-payment-error]");
  const promoStatus = form.querySelector("[data-promo-status]");
  const promoInput = form.querySelector("#promo");

  if (selection) {
    empty.hidden = true;
    filled.hidden = false;
    // textContent only: the selection comes from sessionStorage, so it is never trusted as HTML.
    filled.querySelector("[data-s-game]").textContent = selection.gameName;
    filled.querySelector("[data-s-package]").textContent = selection.packageName;
    filled.querySelector("[data-s-total]").textContent = formatUzs(selection.priceUzs, filled.dataset.currencyUnit);
    const values = Object.values(selection.account).filter((value) => typeof value === "string" && value);
    if (values.length) {
      filled.querySelector("[data-s-account]").textContent = values.join(", ");
      filled.querySelector("[data-s-account-row]").hidden = false;
    }
  }

  for (const input of form.querySelectorAll("[data-field] input")) {
    input.addEventListener("input", () => clearError(input));
  }
  for (const radio of form.querySelectorAll('input[name="payment"]')) {
    radio.addEventListener("change", () => {
      paymentError.hidden = true;
    });
  }

  form.querySelector("[data-promo-apply]").addEventListener("click", async () => {
    promoStatus.textContent = "";
    if (!promoInput.value.trim()) return;
    try {
      await api.validatePromo({ code: promoInput.value.trim() });
    } catch (error) {
      if (!(error instanceof ContractNotAvailable)) throw error;
      promoStatus.textContent = promoStatus.dataset.message;
    }
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    status.hidden = true;
    const invalid = validateForm(form);
    const payment = form.querySelector('input[name="payment"]:checked');
    if (!payment) {
      paymentError.textContent = form.dataset.msgPayment;
      paymentError.hidden = false;
      invalid.push(form.querySelector('input[name="payment"]'));
    }
    if (invalid.length) {
      invalid[0].focus();
      return;
    }
    if (!selection) {
      form.querySelector("[data-summary-empty] a").focus();
      return;
    }
    try {
      // The price is deliberately not sent: the server must price the order itself.
      await api.createOrder({
        game: selection.game,
        packageId: selection.packageId,
        account: selection.account,
        contact: { phone: form.phone.value, email: form.email.value },
        paymentMethod: payment.value,
        promoCode: promoInput.value.trim() || null,
      });
    } catch (error) {
      if (!(error instanceof ContractNotAvailable)) throw error;
      status.hidden = false;
    }
  });
}
