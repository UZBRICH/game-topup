# Phase 2: provider and merchant readiness

Research date: 21 December 2026. This is an engineering readiness note, not legal or financial advice. Provider eligibility and terms can change; the authorized adult/business representative must confirm them directly before applying.

## Recommended first payment shape

Start with **one-off payment for a specific order**. The server creates an order using its own catalog price, then creates a provider payment attempt. A verified provider confirmation can mark that exact payment as paid once. A customer wallet, cash-in balance, stored value, or reusable prepaid funds are deliberately out of scope for the first live-payment release.

A wallet creates additional questions about customer funds, liability accounting, refunds, reversals, account ownership, limits, reconciliation and applicable regulation. The existing demo wallet must never be converted into a spendable balance by changing a flag or displayed number.

## Provider findings from official public documentation

### Click Business

Click's current Business pages state that self-employed people, individual entrepreneurs and legal entities may apply as merchants. Its published onboarding information requests identity and business-registration documents and an active business bank account; the exact document set depends on the merchant's legal form and service. Click describes website integration as a merchant product and provides technical documentation after connection.

- Merchant information: https://business.click.uz/en
- Uzbek merchant information: https://business.click.uz/uz
- Integration documentation: https://docs.click.uz/
- Click's official integration sample: https://github.com/click-llc/click-integration-php

Do not infer that a personal HUMO or Visa card is a merchant settlement account. Confirm the eligible business form, contract, settlement account, fiscalization and fee schedule with Click.

### Payme Business

Payme Business's official introduction says merchant cash-register services are available to listed registered business forms and describes registration, adding a business, signing a contract, and configuring a cash register. Its API documentation describes a merchant server integration and a test mode. The exact merchant product and contract determine the permitted flow.

- Business onboarding and merchant products: https://business.help.paycom.uz/
- Merchant API reference: https://developer.help.paycom.uz/
- Payment API reference: https://docs.payme.uz/api/introduction/
- Test integration guide: https://docs.payme.uz/getting-started/get-started/

Do not collect or transmit card numbers/CVV through this platform. Payme's Direct integration documentation states that collecting card data on the merchant site requires PCI DSS SAQ D compliance; that is not the architecture selected for this project.

### Paynet

Paynet's official developer guide (v3.4, June 2026) describes three connection models: Universal Billing, a UWS Connector using JSON-RPC 2.0 methods, and a Custom Connector. The guide says the UWS path requires a web-service URL, credentials and network access for Paynet servers. The appropriate model depends on Paynet's approval and the actual service being offered.

- Official developer guide: https://paynet.uz/developer-guide/en.html

The guide does not by itself establish that a consumer can deposit cash into a general-purpose Game Top-Up wallet. Treat direct order payment and wallet funding as separate products, and ask Paynet which model and contract explicitly covers the intended flow.

## Project implementation boundary

1. Keep provider adapters disabled until a real merchant contract, official credentials and sandbox account are supplied by the authorized adult/business representative.
2. Never put provider secrets in source control, browser JavaScript, Telegram messages, or chat.
3. Create payment attempts only on the server, using a server-calculated order amount in integer UZS.
4. Verify provider callbacks against raw request bytes using the exact provider-documented authentication/signature procedure.
5. Match merchant account, provider, internal payment reference, provider transaction ID, amount and currency before accepting a success event.
6. Treat browser redirects, screenshots, uploaded receipts and customer messages as untrusted; none is payment confirmation.
7. Make callback processing idempotent. Repeated events must not create another ledger posting or trigger fulfillment twice.
8. Keep payment capture, ledger posting and order-state change in one database transaction.
9. Store only the minimum webhook data needed for audit and dispute handling; define retention and access controls before production.
10. Reconcile provider settlement reports against captured payments and ledger postings.
11. Keep refunds and reversals explicit, audited and idempotent.
12. Keep supplier fulfillment disabled until a separate supplier agreement and tested integration exist.

## Age, business and account requirements

The project owner is a minor. Do not create a merchant account using inaccurate age, identity, business or bank details, and do not bypass a provider's eligibility checks. An authorized adult must confirm the lawful business arrangement and be the actual contracting representative where required by the provider. The provider and qualified local adviser should confirm the correct legal form, tax/fiscal receipt duties, consumer terms, personal-data handling, refunds and settlement arrangements.

This project must not route customer money through a personal card and treat a manual transfer to another personal card as an automated merchant payment. Card-to-card transfers do not provide the server with an authenticated payment event or reliable order reconciliation.

## Go-live checklist (must remain unchecked until independently verified)

- [ ] Authorized adult/business representative and eligible merchant legal form confirmed.
- [ ] Provider confirms merchant eligibility and signs the applicable contract.
- [ ] Business settlement account and fiscalization requirements confirmed.
- [ ] Official sandbox credentials and current integration documents received securely.
- [ ] Provider-specific signature/authentication and callback IP requirements implemented and tested.
- [ ] Duplicate, delayed, replayed, out-of-order, underpaid, overpaid and wrong-currency callbacks tested.
- [ ] Refund, reversal, settlement and daily reconciliation procedures documented.
- [ ] Privacy, retention, support, dispute and incident procedures reviewed.
- [ ] Live credentials entered by the authorized representative into the deployment secret store.
- [ ] Explicit adult/operator go-live sign-off recorded.

Until every item is complete, production remains demo-only and all live provider adapters remain disabled.
