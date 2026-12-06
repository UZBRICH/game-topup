"""Add demo-order links and conversation messages to support tickets."""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0005_support_inbox"
down_revision = "0004_private_order_history"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("support_tickets", sa.Column("demo_order_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.create_foreign_key(
        "fk_support_tickets_demo_order_id_demo_orders", "support_tickets",
        "demo_orders", ["demo_order_id"], ["id"],
    )
    op.create_index("ix_support_tickets_user_created", "support_tickets", ["user_id", "created_at"])
    op.create_check_constraint(
        "ck_support_tickets_support_ticket_status_valid",
        "support_tickets",
        "status IN ('open', 'in_progress', 'waiting_customer', 'closed')",
    )
    op.create_table(
        "support_ticket_messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("ticket_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("author_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("author_admin_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("author_role", sa.String(length=20), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["ticket_id"], ["support_tickets.id"]),
        sa.ForeignKeyConstraint(["author_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["author_admin_user_id"], ["admin_users.id"]),
        sa.CheckConstraint(
            "(author_role = 'customer' AND author_user_id IS NOT NULL AND author_admin_user_id IS NULL) "
            "OR (author_role = 'operator' AND author_user_id IS NULL AND author_admin_user_id IS NOT NULL)",
            name="ck_support_ticket_messages_support_ticket_message_author_valid",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_support_ticket_messages_ticket_created", "support_ticket_messages", ["ticket_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_support_ticket_messages_ticket_created", table_name="support_ticket_messages")
    op.drop_table("support_ticket_messages")
    op.drop_constraint(
        "ck_support_tickets_support_ticket_status_valid",
        "support_tickets",
        type_="check",
    )
    op.drop_index("ix_support_tickets_user_created", table_name="support_tickets")
    op.drop_constraint("fk_support_tickets_demo_order_id_demo_orders", "support_tickets", type_="foreignkey")
    op.drop_column("support_tickets", "demo_order_id")
