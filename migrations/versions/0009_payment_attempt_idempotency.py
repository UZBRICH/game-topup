"""Add idempotency keys to payment attempts."""

import sqlalchemy as sa
from alembic import op


revision = "0009_payment_attempt_idempotency"
down_revision = "0008_ledger_transactions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("payments", sa.Column("idempotency_key", sa.String(length=120), nullable=True))
    op.create_unique_constraint(
        "uq_payments_order_id_idempotency_key",
        "payments",
        ["order_id", "idempotency_key"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_payments_order_id_idempotency_key",
        "payments",
        type_="unique",
    )
    op.drop_column("payments", "idempotency_key")
