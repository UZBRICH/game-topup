# Promotions and loyalty readiness design

This document records safe implementation requirements for future promotions and rewards. It is not an enabled feature and does not authorize live discounts, balances, or rewards.

## Current preview behavior

- The checkout promo field is informational only. Validation is unavailable in preview mode.
- The demo-order API rejects every non-empty promo code before rate limiting or persistence.
- Demo order totals always use the server-side illustrative catalogue price.
- Demo orders do not create promo redemptions, loyalty points, wallet credits, or ledger entries.
- Existing `PromoCode` and `PromoRedemption` records are linked to real `Order` records. Their current fields are not sufficient for a safe customer-facing promotion lifecycle.

## Promotion requirements before implementation

A complete promotion design must define and persist:

1. A normalized, unique code and explicit active/disabled state.
2. Start and end timestamps with a documented timezone policy.
3. Discount type and value (fixed UZS or percentage), plus a maximum discount for percentage offers.
4. Minimum eligible subtotal, eligible products/games, and any exclusions.
5. Global redemption cap and per-customer redemption cap.
6. Whether guest redemption is prohibited. The initial safe default should be signed-in, phone-verified customers only.
7. A server-calculated discount snapshot and final payable amount on the order. Never trust a browser-supplied discount or total.
8. A unique redemption-to-order relationship and transaction-safe reservation/commit behavior so concurrent requests cannot exceed limits.
9. An idempotent redemption key and audit trail for creation, cancellation, expiry, and operator changes.
10. Clear handling for cancelled, failed, refunded, and partially refunded orders. A redemption must not silently become reusable without a documented policy.

The order, discount snapshot, and redemption reservation must be committed atomically. Eligibility must be rechecked under appropriate database locks at order creation; a separate “validate code” request is only a preview and cannot reserve a discount.

No promo UI should claim a discount has been applied until the authoritative order response includes the calculated discount and final amount. The preview checkout must continue rejecting promo codes until that complete flow exists.

## Loyalty and referral requirements

- Points may be earned only from a verified, settled real-payment event, never from demo orders, order creation, payment intent creation, or an unverified webhook.
- Awarding must be idempotent against the provider event and the underlying payment/order.
- The ledger must record immutable earning and reversal transactions with balanced entries and stable idempotency keys.
- Refunds, chargebacks, cancellations, duplicate provider events, and manual adjustments need explicit reversal rules and operator audit records.
- Referral rewards must not be issued merely because an account signs up or places a demo order. Eligibility should require a first qualifying settled purchase and anti-abuse checks.
- Reward expiry, redemption value, minimum spend, and customer-facing terms must be disclosed before enabling the program.
- Customer balances must be derived from ledger entries, not editable counters.

## Release gates

Before either feature is enabled:

- An authorized adult business owner has confirmed the applicable provider, commercial, and customer terms.
- Real payment sandbox callbacks and reconciliation are verified end to end.
- Database constraints and concurrency tests cover redemption caps and idempotency.
- Refund/reversal tests pass.
- Operator audit, monitoring, backup, and restore procedures are verified.
- Customer-facing terms and support procedures are reviewed.

Until these gates are met, promotions and loyalty remain disabled. This design does not change payment, wallet, fulfilment, or demo-order behavior.
