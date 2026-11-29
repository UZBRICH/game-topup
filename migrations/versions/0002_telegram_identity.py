"""Link verified Telegram identities and phone numbers to user accounts."""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002_telegram_identity"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "telegram_identities",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("telegram_user_id", sa.BigInteger(), nullable=False),
        sa.Column("phone_number", sa.String(length=32), nullable=False),
        sa.Column("phone_verified_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_telegram_identities_user_id_users"),
        sa.PrimaryKeyConstraint("id", name="pk_telegram_identities"),
        sa.UniqueConstraint("user_id", name="uq_telegram_identities_user_id"),
        sa.UniqueConstraint("telegram_user_id", name="uq_telegram_identities_telegram_user_id"),
        sa.UniqueConstraint("phone_number", name="uq_telegram_identities_phone_number"),
    )


def downgrade() -> None:
    op.drop_table("telegram_identities")
