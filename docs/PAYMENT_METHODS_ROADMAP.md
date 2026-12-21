# Payment methods roadmap

## Current state

The platform is a preview/demo store. Click and Payme are not connected. A selected method in the website demo checkout is only a saved preference; it does not create an invoice, debit a wallet, confirm payment, or fulfil a game top-up. The Telegram Mini App accepts only the demo payment method. Its displayed wallet credit is illustrative and non-spendable.

Keep all real-money operations disabled while the project is in demo mode.

## Planned payment methods

| Method | Intended customer experience | Current state |
| --- | --- | --- |
| Click | Pay an order online | Planned; no merchant integration |
| Payme | Pay an order online | Planned; no merchant integration |
| Paynet cash terminals | Pay a specific order at an approved terminal | Future investigation; no integration |
| Customer wallet deposits | Deposit cash/card funds for later spending | Deferred pending separate legal, accounting and provider review |

## Paynet: distinguish the product flows

### A. Pay for a particular order at a terminal

1. Customer creates an order and selects an approved Paynet flow.
2. The server creates a pending payment and obtains a provider-approved payment reference/invoice.
3. Customer pays against that reference using the provider's documented channel.
4. The platform receives an authenticated server-to-server confirmation or independently verifies status using the official provider API.
5. The server validates provider identity, merchant, reference, expected amount, currency and current payment state.
6. An idempotent database transaction records the capture and balanced ledger posting. Only then may the order proceed to a separately authorized fulfillment workflow.

A browser return page, customer-uploaded receipt or customer message must never count as payment confirmation.

### B. Deposit funds into a reusable customer balance

This is a separate product, not a shortcut for paying orders. It would require provider and legal approval for stored customer funds, a wallet liability account, double-entry ledger controls, deposit limits, reversals/refunds, account ownership rules, reconciliation and clear customer terms. The current demo wallet is not a real-money wallet.

## Architecture principles

- Keep the storefront independent from provider-specific APIs.
- Use a server-side payment service boundary with provider adapters.
- Create payment attempts on the server using server-calculated order totals; never trust a price sent by the browser.
- Verify callbacks using the provider's official signature/authentication mechanism and documented source requirements.
- Make callbacks idempotent and safe against duplicates, retries, delays and out-of-order delivery.
- Match provider, merchant account, payment reference, amount and currency before accepting a success event.
- Record all money movements in an immutable, balanced ledger; do not edit balances directly.
- Reconcile provider settlements and unmatched terminal payments.
- Support pending, expired, failed, reversed, refunded and manual-review states.
- Keep provider credentials in the deployment secret store; never commit or paste secrets into chat.
- Use official sandbox environments first and add contract tests using provider-supplied test vectors.

## Required before implementing a real provider

See [Phase 2 provider and merchant readiness](PHASE_2_PROVIDER_READINESS.md) for current official provider documentation and the go-live checklist. The authorized adult/business representative must confirm provider eligibility, merchant contract, business settlement account, fiscalization, refunds and other operating requirements.

## Safe demo treatment

Until those requirements are met:
- Keep Click, Payme and Paynet clearly labelled as “coming later” or demo-only.
- Do not display a real payment reference or imply that cash has been received.
- Keep demo order records separate from real payments, fulfilments and ledger entries.
- Keep demo wallet credit non-spendable and visibly labelled as illustrative.
