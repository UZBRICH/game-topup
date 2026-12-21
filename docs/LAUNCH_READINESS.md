# Production launch readiness

## Current operating mode

Game Top-Up remains a **preview/demo platform**. Sample package prices are illustrative. Demo orders, demo analytics, support requests, and the demo wallet do not represent real transactions or money.

The following must remain disabled until the relevant launch gates are complete:

- Click and Payme charge initiation and callbacks
- Real supplier requests and game top-ups
- Refund execution
- Any wallet balance that could be mistaken for spendable funds

## Implemented preview capabilities

- Uzbek, Russian, and English storefront
- Game catalogue with package availability labels, search, category filters, and sorting
- Telegram-verified customer accounts and private order history
- Customer and operator order activity timelines
- Operator order search, status filters, and pagination
- Customer support tickets, private conversation history, operator replies, and status management
- Operator-managed illustrative package prices shared by the website, demo order creation, and Telegram bot previews
- Operator-only supplier and product-mapping readiness inventory and localized dashboard (configuration visibility only; no supplier API calls)
- Expanded illustrative packages for Clash of Clans, Standoff 2, Telegram Stars, and Telegram Premium; account-field collection is aligned between storefront and Mini App
- Database readiness endpoint at `/health/ready` and documented monitoring/backup-restore runbook; actual Render backup and alert configuration still requires owner verification
- Aggregate demo-order analytics with explicit non-revenue labels
- Operator audit records for administrative changes

## Required launch gates

### 1. Payments

- Complete Click and Payme merchant onboarding and production verification.
- Implement provider-specific payment creation using official documentation and sandbox credentials first.
- Verify webhook signatures and event authenticity.
- Make payment callbacks idempotent and safe against duplicate, delayed, or out-of-order events.
- Reconcile provider settlements against internal orders and ledger entries.
- Implement and test refunds, chargebacks, and payment-failure handling.
- Never mark an order paid based only on a browser redirect or client-side message.

### 2. Suppliers and fulfilment

- Select verified suppliers and obtain written API documentation and sandbox access.
- Confirm supported games, package IDs, regions, account fields, prices, stock, and service-level expectations.
- Store supplier credentials only in environment variables or a dedicated secret store.
- Add request signing, idempotency keys, timeouts, bounded retries, and duplicate-fulfilment protection.
- Handle pending, failed, partially fulfilled, and manually reviewed orders.
- Reconcile supplier results with customer-visible order states.
- Do not advertise a package as available until its supplier route has been verified.

### 3. Order and financial lifecycle

- Define the production state machine from order creation through payment, fulfilment, completion, cancellation, and refund.
- Ensure every money movement is represented by balanced immutable ledger entries.
- Add reconciliation and operational reports for payments, supplier costs, fees, refunds, and settlement differences.
- Keep demo order tables and sample price overrides separate from real payment and fulfilment records.

### 4. Infrastructure and deployment

- Use an always-on production service; a sleeping free web service is unsuitable for reliable payment webhooks and time-sensitive order updates.
- Use managed PostgreSQL with automated backups and a tested restore procedure.
- Confirm Redis availability for rate limits, short-lived login challenges, and any required background coordination.
- Run migrations in a controlled release step and verify rollback procedures.
- Configure HTTPS, secure cookies, trusted hosts, CORS/CSRF policy, and production logging.
- Add uptime, error-rate, database, webhook, and queue monitoring with alerts.

### 5. Customer trust and support

- Publish clear terms of service, privacy policy, refund policy, and contact information.
- Explain which games and packages are genuinely supported, expected delivery times, and what happens when fulfilment fails.
- Define support response ownership and escalation.
- Set data retention and account-deletion procedures.
- Do not display sample prices, demo credits, or preview statuses as real offers or balances.

### 6. Verification before launch

- Complete end-to-end tests using payment and supplier sandboxes.
- Test duplicate callbacks, webhook retries, provider downtime, supplier timeouts, invalid player IDs, cancellations, and refunds.
- Perform authorization tests for customer, guest, and operator roles.
- Perform CSRF, session, rate-limit, and dependency/security scans.
- Test backups and database restore.
- Run a monitored limited pilot before public launch.

## Render environment review

Confirm and document the production values for:

- APP_ENV=production
- APP_SECRET_KEY — strong, unique, and never reused from development
- DATABASE_URL — managed PostgreSQL connection
- REDIS_URL — production Redis connection
- COOKIE_SECURE=true
- ADMIN_PHONE_NUMBER and ADMIN_TELEGRAM_USERNAME — both set to the intended owner
- BOT_TOKEN, TELEGRAM_WEBHOOK_SECRET, and TELEGRAM_WEBHOOK_URL — only if the webhook bot is enabled
- MINI_APP_URL — verified HTTPS URL
- migration execution strategy — explicit and tested

## Go-live decision

**Not production-ready yet.** The preview experience can be reviewed and tested, but payment processing, supplier fulfilment, refund operations, and production infrastructure checks remain launch blockers. Do not enable real payments or fulfilment merely by changing a demo flag.
