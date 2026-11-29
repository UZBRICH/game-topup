/**
 * Integration boundary between the storefront and the backend.
 *
 * None of these operations exist in the backend yet, so each one rejects with
 * ContractNotAvailable and the UI says so. Nothing is simulated, and no URL is guessed.
 * When ChatGPT's API contract is agreed (see docs/FRONTEND_INTEGRATION.md), replace the body
 * of the matching function; the callers already handle the result.
 */

export class ContractNotAvailable extends Error {
  constructor(operation) {
    super(`Backend contract not available: ${operation}`);
    this.name = "ContractNotAvailable";
    this.operation = operation;
  }
}

const unavailable = (operation) => async () => {
  throw new ContractNotAvailable(operation);
};

export const api = {
  /** { game, packageId, account, contact: {phone, email}, paymentMethod, promoCode } -> order + payment redirect */
  createOrder: unavailable("createOrder"),
  /** { code } -> discount preview */
  validatePromo: unavailable("validatePromo"),
  /** { order_number, contact } -> customer-facing order status */
  trackOrder: unavailable("trackOrder"),
  /** { email, password } */
  signIn: unavailable("signIn"),
  /** { email, password, confirm } */
  register: unavailable("register"),
  /** { name, contact, order_number, message } */
  sendSupportMessage: unavailable("sendSupportMessage"),
};
