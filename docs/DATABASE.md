# Database conventions

- UUID primary keys generated in the application; UTC-aware timestamps.
- All monetary values are integer UZS, never floats.
- Order item price/name and supplier SKU are immutable purchase snapshots.
- Payment attempts are separate rows with an order-scoped idempotency key. Attempt amounts are copied from the locked server-side order total; the browser never supplies the payable amount. A second pending attempt is blocked until the first is resolved. Every actual capture must be recorded; duplicate captures are flagged for review and never trigger a second fulfillment.
- Ledger rows and admin audit rows are append-only. Corrections use reversing entries.
- Ledger transactions have a unique idempotency key and a durable header row. Each header anchors its immutable balanced debit/credit entries; retries with identical data return the original transaction, while key reuse with different data is rejected.
- Ledger entries reference their ledger transaction header with a restrictive foreign key.
- Financial rows are not deleted by cascading foreign keys.
- The initial migration uses PostgreSQL triggers for ledger balance and immutability; it must be verified on PostgreSQL before acceptance.
- All payment, webhook, ledger and refund state changes must be committed atomically. A provider callback must not be acknowledged as processed before its durable event record and related state transition commit.
