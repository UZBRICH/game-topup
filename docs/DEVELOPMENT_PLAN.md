# Development plan

## Phase 2 — Foundation

- [x] Repository and feature branch
- [x] Initial configuration and application layout
- [x] PostgreSQL 16 and Redis 7 Compose services
- [x] Initial 19 domain models
- [x] Order, payment and fulfillment transition validators
- [x] Initial balanced ledger posting helper
- [x] Alembic baseline migration with PostgreSQL ledger triggers
- [ ] Run dependency installation, migrations and tests against PostgreSQL
- [ ] Review concurrency, trigger and refund-cap behavior

## Later phases

1. Catalog and admin workflows
2. Verify official supplier documentation; implement one approved supplier
3. Click/Payme sandbox integrations after official documentation review
4. Website and Telegram bot; bot uses authenticated HTTP API
5. Reconciliation, end-to-end tests and production readiness

No real credentials or live integrations are part of this phase.
