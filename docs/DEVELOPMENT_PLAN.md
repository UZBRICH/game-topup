# Development plan

## Phase 1 — demo storefront

- [x] Localized storefront and demo checkout
- [x] Demo-only payment wording and order persistence
- [x] Security and regression tests
- [x] Deployed demo on Render

## Phase 2 — payment and ledger foundation

- [x] Idempotent ledger transaction anchors
- [x] Server-priced payment attempts and ownership checks
- [x] PostgreSQL migration and test coverage
- [x] Provider and merchant readiness research
- [ ] Merchant onboarding and provider-specific sandbox verification (external prerequisite)

## Phase 3 — fulfilment foundation

- [x] Paid-order-only local fulfilment queue service
- [x] Active supplier mapping validation
- [x] Deterministic request keys and idempotent queue creation
- [x] Fail-closed behavior for missing supplier mappings
- [x] PostgreSQL tests for queue eligibility and duplicate calls
- [x] Operator queue visibility and manual-review action
- [x] Audit logging for operator review
- [ ] Supplier contract and approved integration documentation
- [ ] Outbox/worker and provider-specific adapter (after supplier approval)
- [x] Customer-facing real-order progress (account-scoped, read-only status view)
- [ ] End-to-end sandbox tests with approved supplier

## Phase 4/5 — marketplace operations and reliability

- [x] Operator-only supplier and product-mapping readiness API and localized dashboard
- [x] Expanded illustrative catalogue with customer account fields in storefront and Mini App
- [x] Database readiness endpoint regression coverage
- [x] Monitoring and backup/restore operations runbook
- [ ] Verify actual Render backup configuration and complete an isolated restore exercise
- [ ] Configure workspace alerts and review operational thresholds
- [ ] Demo promotions with safe preview pricing, per-customer limits, and idempotent redemption records
- [ ] Loyalty and referral foundations after real paid-order events exist; no rewards for demo orders
- [ ] Review remaining analytics and support workflow gaps
- [ ] Dependency/security checks and production verification
- [ ] Production payment and supplier sandbox integrations (external onboarding prerequisite)

## Later phases

1. Approved payment-provider sandbox callbacks and reconciliation
2. Approved supplier sandbox integration and end-to-end order fulfilment
3. Production readiness, privacy/consumer terms, support and launch review

No live payment or supplier credentials are part of these phases until the
authorized adult/business representative completes the required onboarding.
