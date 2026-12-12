# Payment methods roadmap

## Current state

The platform is a preview/demo store. Click and Payme are not connected. A selected method in the website demo checkout is only a saved preference; it does not create an invoice, debit a wallet, confirm payment, or fulfil a game top-up. The Telegram Mini App accepts only the demo payment method. Its displayed wallet credit is illustrative and non-spendable.

Keep all real-money operations disabled while the project is in demo mode.

## Planned payment methods

| Method | Intended customer experience | Current state |
| --- | --- | --- |
| Click | Pay an order online | Planned; no merchant integration |
| Payme | Pay an order online | Planned; no merchant integration |
| Paynet cash terminals | Pay cash at a physical terminal using a reference, or potentially deposit cash into a customer balance | Future investigation; no integration |
| Additional methods | Provider-specific checkout or cash-in flow | Add through the same server-side payment boundary |

## Paynet: two possible product flows

The phrase “fill up balance with cash” can mean two different things. Keep these flows separate in the design:

### A. Pay for a particular order at a terminal

1. Customer creates an order and selects Paynet.
2. The server creates a pending payment and obtains a provider-approved payment reference/invoice.
3. The customer enters the required reference at an eligible terminal and pays cash.
4. The provider sends an authenticated server-to-server confirmation, or the platform verifies the transaction through an official status/reconciliation endpoint.
5. The server validates provider identity, reference, expected amount, currency, and current payment state.
6. An idempotent state transition records the payment. Only then may the order proceed to fulfilment in a future production release.

A browser return page or customer-uploaded receipt must never count as payment confirmation.

### B. Deposit cash into a customer balance

1. Customer requests a balance deposit amount.
2. The server creates a pending wallet-funding transaction and a unique provider reference.
3. Customer pays cash at a terminal.
4. The server independently verifies the provider confirmation and reconciles it.
5. A balanced, immutable ledger posting credits the customer's account exactly once.
6. The customer can later use that ledger-backed balance to pay for an order.

This requires a real wallet liability model, double-entry ledger controls, deposit limits, reversals/refunds, account ownership rules, reconciliation and clear customer terms. The current demo wallet is not reusable as a real-money wallet simply by changing its displayed balance.

## Architecture principles

- Keep the storefront independent from provider-specific APIs.
- Use a server-side payment service boundary with provider adapters (for example, Click, Payme and a future Paynet adapter).
- Store provider transaction identifiers and internal payment references with unique constraints.
- Create payment intents on the server using server-calculated order totals; never trust a price sent by the browser.
- Verify callbacks using the provider's official signature/authentication mechanism and documented source requirements.
- Make callbacks idempotent and safe against duplicates, retries, delays and out-of-order delivery.
- Match provider, merchant account, payment reference, amount and currency before accepting a success event.
- Record all money movements in an immutable, balanced ledger; do not edit balances directly.
- Reconcile provider settlements and unmatched terminal payments.
- Support pending, expired, failed, reversed, refunded and manual-review states.
- Keep provider credentials in the deployment secret store; never commit or paste secrets into chat.
- Use official sandbox environments first and add contract tests using provider-supplied test vectors.

## Required before implementing a real provider

- Authorized merchant onboarding and provider approval.
- Current official integration documentation for the exact merchant product and flow.
- Sandbox credentials, callback requirements, signature rules, test cards/references and status-query behavior.
- Confirmation whether the provider supports direct order payments, account deposits, or both.
- Settlement timing, fees, refund/reversal rules, terminal availability and support escalation details.
- A reviewed operational and legal setup handled by an authorized adult/business representative.

Do not invent endpoints, signature algorithms, terminal workflows or credentials. Implement only what the provider's official documentation specifies.

## Safe demo treatment

Until those requirements are met:
- Keep Click, Payme and Paynet clearly labelled as “coming later” or demo-only.
- Do not display a real payment reference or imply that cash has been received.
- Keep demo order records separate from real payments, fulfilments and ledger entries.
- Keep demo wallet credit non-spendable and visibly labelled as illustrative.
