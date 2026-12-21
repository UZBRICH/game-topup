# Phase 3 — order fulfilment foundation

Research and implementation baseline: 21 December 2026.

## Goal

Build an internal, auditable workflow for orders already confirmed as paid by a
trusted payment-confirmation service. This phase does not activate real payments or
contact game-credit suppliers.

## Included

- Paid-order-only queue creation, with order and item row locks.
- Active supplier and supplier-product mapping validation.
- Use of the server-stored supplier SKU snapshot.
- Deterministic request keys and idempotent first-attempt queue creation.
- Paid-to-processing transition in the caller-owned database transaction.
- Operator-only queue visibility, with no customer account identifiers exposed.
- Operator action to flag queued items for manual review, requiring a reason.
- Audit log for manual-review actions.
- No endpoint can mark an item delivered or claim a supplier accepted it.

## Remaining before a real supplier integration

1. Verify supplier legitimacy, terms, permitted game/account operations, service
   availability, price feeds, settlement terms and support escalation directly with
   the supplier and authorized business representative.
2. Obtain written authorization and current technical documentation before writing
   a supplier adapter.
3. Keep credentials in the deployment secret store, never in source control or
   browser code.
4. Add an outbox/worker with bounded retries, timeouts, idempotency and a
   `review_required` path for ambiguous supplier responses.
5. Do not retry an unknown supplier result unless the supplier confirms idempotency.
6. Customer-facing real-order progress is implemented as a read-only, account-scoped
   view of server-side order and fulfilment records. The view deliberately does not
   claim payment or game-credit delivery based only on a status label.
7. Test concurrency, delayed responses, timeouts, partial fulfilment, supplier
   outages, cancellation and refund escalation.
8. Complete adult-led business, merchant and supplier onboarding before accepting
   real customer orders.

## Safety boundary

The storefront remains a demo. Demo orders are not bridged into the real order,
payment or fulfilment tables. This phase does not mark orders as paid, process real
payments, contact suppliers, deliver game credits, handle refunds, or activate
wallet cash-in. A payment screenshot, customer message or browser redirect is not
proof of payment.
