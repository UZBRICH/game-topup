"""Persist clearly labelled preview orders without recording real payments."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision = "0003_demo_orders"
down_revision = "0002_telegram_identity"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "demo_orders",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_number", sa.String(length=24), nullable=False),
        sa.Column("game_slug", sa.String(length=80), nullable=False),
        sa.Column("game_name", sa.String(length=120), nullable=False),
        sa.Column("package_id", sa.String(length=100), nullable=False),
        sa.Column("package_name", sa.String(length=160), nullable=False),
        sa.Column("account_data", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("contact_phone", sa.String(length=32), nullable=True),
        sa.Column("contact_email", sa.String(length=320), nullable=True),
        sa.Column("payment_method", sa.String(length=20), nullable=False),
        sa.Column("total_uzs", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("language", sa.String(length=2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("total_uzs > 0", name="ck_demo_orders_total_positive"),
        sa.PrimaryKeyConstraint("id", name="pk_demo_orders"),
        sa.UniqueConstraint("order_number", name="uq_demo_orders_order_number"),
    )


def downgrade() -> None:
    op.drop_table("demo_orders")
