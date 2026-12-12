# Frontend and demo integration contract

Status: **the website and Telegram Mini App are preview/demo experiences.** The storefront supports Uzbek, Russian and English, a shared illustrative catalogue, demo-order creation, private account order history, customer support, and operator tools. No real payment, wallet debit, supplier request, or game top-up is performed.

## Current user-facing capabilities

| Area | Current implementation | Boundary |
| --- | --- | --- |
| Storefront | Jinja2 pages under `/uz`, `/ru`, `/en`; vanilla JavaScript and built Tailwind CSS | All prices and availability are illustrative |
| Catalogue | `GET /api/demo/catalog`; shared game/package catalogue and operator-managed sample prices | Not a live supplier stock or price feed |
| Checkout | `POST /api/demo/orders` | Persists a demo order only; no payment or fulfilment |
| Payment choice | Demo checkout can record a selected method as a preference | Click/Payme are not contacted; no invoice or payment confirmation is created |
| Public tracking | `POST /api/demo/orders/track` | Retired with HTTP 410; contact-based public lookup is intentionally disabled |
| Website account | Telegram-verified sign-in via `/api/auth/telegram/start`, `/verify`, `/api/auth/me` and `/logout` | Requires an existing phone-verified Telegram identity |
| Private order history | `GET /api/account/orders` | Returns only demo orders for the authenticated account; guest orders are not linked |
| Customer support | `/api/support/tickets` and ticket message endpoints | Authenticated customers only; tickets are not a real-time chat service |
| Telegram Mini App | Signed Telegram `initData` account verification, demo orders, private order history and support | Mini App order creation accepts only `payment_method: "demo"` |
| Operator tools | Admin order/status, catalogue-price, support, news and analytics APIs/pages | All order and analytics data is demo data; changes are audited |

## Demo-order contract

The browser sends a game slug, package ID, game-account fields, contact details, a payment-method preference, and language. It **does not send a price**. The server resolves the current illustrative package price and persists the order in the separate demo-order table.

The response includes an order number, demo status, total in UZS, `payment_status: "not_processed"`, and a localized message that no real payment or top-up occurred.

Important behavior:
- Unknown games and unavailable packages are rejected.
- Game-account fields must match the fields configured for that game.
- A phone number or email is required; a signed-in user's verified phone can be used when the contact phone is omitted.
- Promo codes are not enabled.
- Repeated demo orders have a short-window limit. This is a demo abuse guard, not a production-grade rate limiter.
- The Mini App rejects Click/Payme selections and accepts only the demo method.
- Public order-number/contact lookup is disabled to avoid exposing private order information.

## Authentication and privacy

Website sign-in uses a short-lived Telegram challenge delivered by the bot. The challenge is single-use, expires after five minutes, and limits incorrect attempts. Successful verification issues a signed HttpOnly session cookie.

The Mini App validates Telegram-signed `initData` server-side and maps the Telegram user ID to a phone-verified identity. Never trust user IDs, phone numbers, prices, order ownership, or payment status supplied by browser JavaScript.

Private account and Mini App responses use `Cache-Control: private, no-store`. Customer order history and support tickets are scoped to the authenticated server-side account. Public order lookup by order number plus phone/email remains disabled.

## Demo-only payment boundary

The demo wallet shown in the Mini App is illustrative, non-spendable credit. The demo checkout can record a payment-method preference for UI testing, but that preference is not evidence of payment. No browser redirect, screenshot, customer message, or client-side status may ever mark an order as paid.

Keep `app/web/site.py` setting `DEMO_MODE = True` until a separately reviewed production payment and fulfilment release is ready. Do not enable live payments or suppliers by changing a flag alone.

## Future payment integration requirements

See [Payment methods roadmap](PAYMENT_METHODS_ROADMAP.md). Any real provider must be implemented server-side from official merchant documentation and sandbox access. Payment confirmation must come from an authenticated provider callback or reconciliation process, be idempotent, and match the expected order/reference, amount and currency. A customer-facing success page is not proof of payment.

The Paynet cash-terminal idea may be implemented as either:
1. payment of a specific order using a provider-issued reference; or
2. a cash deposit into a real customer account balance, followed by a separate wallet payment for an order.

These are different financial flows. The second requires a properly designed, immutable ledger and reconciliation; the current demo wallet is not a real balance.

## Render deployment notes

The current Render web service is configured to run the Dockerfile and listens on the configured `PORT`. Its health endpoint is `/health`; `/health/ready` also checks database readiness. The frontend CI workflow builds the Docker image and exercises the local container; that does not prove that the live Render hostname, Telegram webhook, or external dependencies are healthy.

Keep the Render host allowlist aligned with the service hostname and any verified custom domain. Keep `APP_SECRET_KEY`, database credentials, Redis URL, bot token and webhook secret in the Render environment, never in source control or chat.

## Known launch blockers

- No Click or Payme merchant integration, invoices, signed callbacks, settlement reconciliation or refunds.
- No Paynet cash-terminal integration or real customer-balance deposits.
- No verified supplier integration, live stock/price feed, or real game fulfilment.
- No production wallet balance or spendable credit.
- No formal terms, privacy, refund, support SLA, data-retention, backup-restore or external security review.
- Render free web service can sleep when idle and is not suitable for time-sensitive production payment webhooks without an appropriate reliability plan.

The demo can be used to review the customer and operator journeys, but it is **not production-ready for real customer payments or top-ups**.
