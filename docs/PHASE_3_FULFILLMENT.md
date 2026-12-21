# Phase 3 — order fulfilment foundation

Research and implementation baseline: 21 December 2026.

## Goal

Build the internal, auditable workflow that takes an order which has already been
confirmed as paid by a trusted payment-confirmation service and places its items
into a local fulfilment queue. This phase does not activate real payments or contact
game-credit suppliers.

## Included in this foundation

- Require the order to be in the `paid` or `processing` state before queueing.
- Lock the order and its items while building the queue.
- Require an active supplier and active supplier-product mapping for every item.
- Use the server-stored supplier SKU snapshot from the order item.
- Select the lowest-cost active mapping deterministically, with supplier ID as a
  stable tie-breaker.
- Create one queue record per order item using a deterministic request key.
- Make repeated queue requests return the existing first-attempt record.
- Move a paid order to processing in the same caller-owned database transaction.
- Fail closed if a SKU or active supplier mapping is missing.
- Do not make outbound supplier requests, mark an order paid, or handle customer
  funds from this module.

## Required future work before real fulfilment

1. Verify supplier legitimacy, terms, permitted game/account operations, service
   availability, price feeds, settlement terms and support escalation directly with
   the supplier and the authorized business representative.
2. Implement one supplier adapter only after written authorization and current
   technical documentation are available.
3. Keep supplier credentials in the deployment secret store; never commit them or
   expose them to browser code.
4. Add an outbox/worker with bounded retries, timeouts, idempotency and a
   `review_required` path for ambiguous supplier responses.
5. Add operator screens for queue inspection, safe retry authorization and
   reconciliation. Never automatically retry an unknown result unless the supplier
   confirms idempotency semantics.
6. Add customer-facing progress based only on server-side fulfillment records.
7. Test duplicate requests, concurrent workers, delayed responses, timeouts,
   supplier outages, partial fulfilment, cancellation and refund escalation.
8. Complete adult-led business and supplier onboarding before any real customer
   order is accepted.

## Safety boundary

The current storefront remains a demo. Demo orders are separate from the real
`orders` / `payments` / `fulfillments` tables. This phase does not bridge demo
orders into the real order pipeline. No live provider callbacks, supplier calls,
wallet cash-in, or real-money checkout are enabled. An uploaded payment screenshot,
customer message or browser redirect is never proof of payment.
