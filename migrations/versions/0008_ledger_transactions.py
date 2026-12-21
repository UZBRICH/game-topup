"""Add idempotency anchors and foreign keys for ledger transactions."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision = "0008_ledger_transactions"
down_revision = "0007_news_articles"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ledger_transactions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("idempotency_key", sa.String(length=160), nullable=False),
        sa.Column("ref_type", sa.String(length=40), nullable=False),
        sa.Column("ref_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_ledger_transactions"),
        sa.UniqueConstraint(
            "idempotency_key", name="uq_ledger_transactions_idempotency_key"
        ),
    )

    # Preserve existing ledger history by creating one legacy anchor per txn_id.
    op.execute(
        """
        INSERT INTO ledger_transactions (id, idempotency_key, ref_type, ref_id)
        SELECT
            txn_id,
            'legacy:' || txn_id::text,
            MIN(ref_type),
            (ARRAY_AGG(ref_id))[1]
        FROM ledger_entries
        GROUP BY txn_id
        """
    )
    op.create_foreign_key(
        "fk_ledger_entries_txn_id_ledger_transactions",
        "ledger_entries",
        "ledger_transactions",
        ["txn_id"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_ledger_entries_txn_id_ledger_transactions",
        "ledger_entries",
        type_="foreignkey",
    )
    op.drop_table("ledger_transactions")
