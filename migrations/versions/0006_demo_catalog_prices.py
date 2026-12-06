"""Add operator-managed demo catalogue price overrides."""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0006_demo_catalog_prices"
down_revision = "0005_support_inbox"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "demo_catalog_prices",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("game_slug", sa.String(length=80), nullable=False),
        sa.Column("package_id", sa.String(length=100), nullable=False),
        sa.Column("price_uzs", sa.BigInteger(), nullable=False),
        sa.Column("updated_by_admin_user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("price_uzs > 0", name="ck_demo_catalog_prices_demo_catalog_price_positive"),
        sa.ForeignKeyConstraint(["updated_by_admin_user_id"], ["admin_users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("game_slug", "package_id", name="uq_demo_catalog_prices_game_slug"),
    )


def downgrade() -> None:
    op.drop_table("demo_catalog_prices")
