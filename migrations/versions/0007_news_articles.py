"""Create multilingual operator-managed gaming news articles."""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0007_news_articles"
down_revision = "0006_demo_catalog_prices"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "news_articles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(180), nullable=False),
        sa.Column("category", sa.String(32), nullable=False),
        sa.Column("game_slug", sa.String(80), nullable=True),
        sa.Column("cover_image_url", sa.String(1000), nullable=True),
        sa.Column("featured", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("status", sa.String(16), nullable=False, server_default="draft"),
        sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("title_uz", sa.String(180), nullable=False),
        sa.Column("title_ru", sa.String(180), nullable=False),
        sa.Column("title_en", sa.String(180), nullable=False),
        sa.Column("excerpt_uz", sa.String(400), nullable=False),
        sa.Column("excerpt_ru", sa.String(400), nullable=False),
        sa.Column("excerpt_en", sa.String(400), nullable=False),
        sa.Column("body_uz", sa.Text(), nullable=False),
        sa.Column("body_ru", sa.Text(), nullable=False),
        sa.Column("body_en", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("category IN ('game_update','new_release','esports','promotion','platform')", name="ck_news_articles_news_article_category_valid"),
        sa.CheckConstraint("status IN ('draft','published')", name="ck_news_articles_news_article_status_valid"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_news_articles_slug"),
    )
    op.create_index("ix_news_articles_status_publish", "news_articles", ["status", "publish_at", "published_at"])
    op.create_index("ix_news_articles_category", "news_articles", ["category"])


def downgrade() -> None:
    op.drop_index("ix_news_articles_category", table_name="news_articles")
    op.drop_index("ix_news_articles_status_publish", table_name="news_articles")
    op.drop_table("news_articles")
