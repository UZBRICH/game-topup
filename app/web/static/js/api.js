/**
 * Storefront API boundary. Demo checkout is connected; customer order history is private
 * and loaded through the account API. Real payments and supplier actions remain disabled.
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

async function request(path, options = {}) {
  const response = await fetch(path, {
    credentials: "same-origin",
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || data.error?.message || "The request could not be completed.");
  }
  return data;
}

export const api = {
  /** Persists a preview order. No payment is started. */
  createOrder: ({ game, packageId, account, contact, paymentMethod, promoCode }) =>
    request("/api/demo/orders", {
      method: "POST",
      body: JSON.stringify({
        game,
        package_id: packageId,
        account,
        contact,
        payment_method: paymentMethod,
        promo_code: promoCode,
        language: document.documentElement.lang || "uz",
      }),
    }),
  /** Promo codes are intentionally unavailable in preview mode. */
  validatePromo: unavailable("validatePromo"),
  signIn: unavailable("signIn"),
  register: unavailable("register"),
  sendSupportMessage: unavailable("sendSupportMessage"),
};
