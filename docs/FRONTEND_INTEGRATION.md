# Frontend integration contracts

Status: **the storefront is a preview, not an operational checkout.** Its current package catalog
returns no live products and all order, promo, tracking, sign-in, registration and support API
operations intentionally report that their backend contracts are unavailable. Ordering remains
disabled. Do not present demo data as purchasable inventory.

## Current working surfaces

- Localized storefront pages: Uzbek, Russian and English.
- Five game information pages.
- Telegram preview bot with language selection and clearly labelled demo package examples.
- Telegram Mini App signed-initData account lookup.
- Phone-share account linking, backed by the `telegram_identities` migration.
- PostgreSQL schema for future order, payment, fulfillment and ledger workflows.

## Not implemented

- Persistent public package catalog and supplier stock.
- Website customer authentication and guest checkout.
- Real order creation, order tracking and promo validation.
- Click or Payme payment initiation, callbacks or reconciliation.
- Supplier fulfillment and refunds.
- Spendable customer wallets.

These features must not be enabled by flipping `ORDERING_ENABLED` alone. They require tested
backend contracts, security controls, supplier agreements and provider sandbox verification.

## Render deployment

Use the Docker runtime and repository Dockerfile. The container applies Alembic migrations before
starting Uvicorn, then listens on `0.0.0.0:$PORT` (falling back to 8000 locally). Configure
`APP_ENV=production`, `APP_SECRET_KEY`, `DATABASE_URL` using the asyncpg URL form,
`REDIS_URL`, and `COOKIE_SECURE=true`. Telegram settings are optional, but when enabled the
following must be configured together: `BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET`,
`TELEGRAM_WEBHOOK_URL` (HTTPS), and optionally `MINI_APP_URL`.

For a multi-instance production deployment, run Alembic once in a release/pre-deploy job rather
than on every application startup. Verify `/health`, `/health/ready`, the localized home page
and static assets after deployment. Do not enable live payments or supplier calls in this preview.
