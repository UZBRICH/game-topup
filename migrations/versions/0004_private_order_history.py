"""Attach preview orders to verified users and retain verified Telegram usernames."""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0004_private_order_history"
down_revision = "0003_demo_orders"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "demo_orders",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_demo_orders_user_id_users",
        "demo_orders",
        "users",
        ["user_id"],
        ["id"],
    )
    op.create_index("ix_demo_orders_user_id", "demo_orders", ["user_id"], unique=False)
    op.add_column(
        "telegram_identities",
        sa.Column("telegram_username", sa.String(length=64), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("telegram_identities", "telegram_username")
    op.drop_index("ix_demo_orders_user_id", table_name="demo_orders")
    op.drop_constraint("fk_demo_orders_user_id_users", "demo_orders", type_="foreignkey")
    op.drop_column("demo_orders", "user_id")
