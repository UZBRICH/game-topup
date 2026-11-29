# Database conventions

- UUID primary keys generated in the application; UTC-aware timestamps.
- All monetary values are integer UZS, never floats.
- Order item price/name and supplier SKU are immutable purchase snapshots.
- Payment attempts are separate rows. Every actual capture must be recorded; duplicate captures are flagged for review and never trigger a second fulfillment.
- Ledger rows and admin audit rows are append-only. Corrections use reversing entries.
- Financial rows are not deleted by cascading foreign keys.
- The initial migration uses PostgreSQL triggers for ledger balance and immutability; it must be verified on PostgreSQL before acceptance.
