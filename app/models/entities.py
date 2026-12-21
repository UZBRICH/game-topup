import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Index,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class User(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str | None] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    preferred_language: Mapped[str] = mapped_column(String(2), default="uz", nullable=False)


class Game(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "games"

    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class GameTranslation(UUIDPrimaryKey, Base):
    __tablename__ = "game_translations"
    __table_args__ = (UniqueConstraint("game_id", "language"),)

    game_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("games.id"))
    language: Mapped[str] = mapped_column(String(2))
    name: Mapped[str] = mapped_column(String(120))


class Supplier(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "suppliers"

    name: Mapped[str] = mapped_column(String(120))
    code: Mapped[str] = mapped_column(String(60), unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)


class Product(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "products"
    __table_args__ = (CheckConstraint("price_uzs >= 0", name="price_nonnegative"),)

    game_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("games.id"))
    sku: Mapped[str] = mapped_column(String(100), unique=True)
    name: Mapped[str] = mapped_column(String(160))
    price_uzs: Mapped[int] = mapped_column(BigInteger)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)


class DemoCatalogPrice(UUIDPrimaryKey, TimestampMixin, Base):
    """Operator-managed illustrative price override for a demo storefront package."""

    __tablename__ = "demo_catalog_prices"
    __table_args__ = (
        UniqueConstraint("game_slug", "package_id"),
        CheckConstraint("price_uzs > 0", name="demo_catalog_price_positive"),
    )

    game_slug: Mapped[str] = mapped_column(String(80), nullable=False)
    package_id: Mapped[str] = mapped_column(String(100), nullable=False)
    price_uzs: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_by_admin_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("admin_users.id"), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )


class SupplierProduct(UUIDPrimaryKey, Base):
    __tablename__ = "supplier_products"
    __table_args__ = (
        UniqueConstraint("supplier_id", "supplier_sku"),
        CheckConstraint("cost_uzs >= 0", name="cost_nonnegative"),
    )

    supplier_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("suppliers.id"))
    product_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("products.id"))
    supplier_sku: Mapped[str] = mapped_column(String(120))
    cost_uzs: Mapped[int] = mapped_column(BigInteger)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)


class Order(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "orders"
    __table_args__ = (UniqueConstraint("user_id", "idempotency_key"),)

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    idempotency_key: Mapped[str] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(32), default="created")
    total_uzs: Mapped[int] = mapped_column(BigInteger)


class OrderItem(UUIDPrimaryKey, Base):
    __tablename__ = "order_items"

    order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"))
    product_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("products.id"))
    product_name_snapshot: Mapped[str] = mapped_column(String(160))
    unit_price_uzs: Mapped[int] = mapped_column(BigInteger)
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    supplier_sku_snapshot: Mapped[str | None] = mapped_column(String(120))


class Payment(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint("provider", "provider_txn_id"),
        UniqueConstraint(
            "order_id", "idempotency_key", name="uq_payments_order_id_idempotency_key"
        ),
        CheckConstraint("amount_uzs >= 0", name="amount_nonnegative"),
    )

    order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"))
    provider: Mapped[str] = mapped_column(String(40))
    provider_txn_id: Mapped[str | None] = mapped_column(String(160))
    idempotency_key: Mapped[str | None] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(40), default="pending")
    amount_uzs: Mapped[int] = mapped_column(BigInteger)


class Fulfillment(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "fulfillments"
    __table_args__ = (UniqueConstraint("order_item_id", "attempt_group"),)

    order_item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("order_items.id")
    )
    supplier_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("suppliers.id")
    )
    attempt_group: Mapped[int] = mapped_column(Integer)
    supplier_request_key: Mapped[str] = mapped_column(String(160), unique=True)
    status: Mapped[str] = mapped_column(String(32), default="queued")
    provider_order_id: Mapped[str | None] = mapped_column(String(160))


class Refund(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "refunds"
    __table_args__ = (CheckConstraint("amount_uzs > 0", name="amount_positive"),)

    payment_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("payments.id"))
    amount_uzs: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(32), default="pending")


class LedgerTransaction(UUIDPrimaryKey, Base):
    """Idempotency anchor for one immutable, balanced ledger transaction."""

    __tablename__ = "ledger_transactions"
    __table_args__ = (UniqueConstraint("idempotency_key"),)

    idempotency_key: Mapped[str] = mapped_column(String(160), nullable=False)
    ref_type: Mapped[str] = mapped_column(String(40), nullable=False)
    ref_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class LedgerEntry(UUIDPrimaryKey, Base):
    __tablename__ = "ledger_entries"
    __table_args__ = (CheckConstraint("amount_uzs > 0", name="amount_positive"),)

    txn_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ledger_transactions.id", ondelete="RESTRICT"), index=True
    )
    account: Mapped[str] = mapped_column(String(60))
    direction: Mapped[str] = mapped_column(String(6))
    amount_uzs: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(String(3), default="UZS")
    ref_type: Mapped[str] = mapped_column(String(40))
    ref_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))


class PromoCode(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "promo_codes"

    code: Mapped[str] = mapped_column(String(60), unique=True)
    discount_uzs: Mapped[int] = mapped_column(BigInteger)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)


class PromoRedemption(UUIDPrimaryKey, Base):
    __tablename__ = "promo_redemptions"
    __table_args__ = (
        UniqueConstraint("user_id", "promo_code_id"),
        UniqueConstraint("order_id"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    promo_code_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("promo_codes.id")
    )
    order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"))


class WebhookEvent(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "webhook_events"
    __table_args__ = (UniqueConstraint("provider", "event_id"),)

    provider: Mapped[str] = mapped_column(String(40))
    event_id: Mapped[str] = mapped_column(String(180))
    raw_body: Mapped[bytes] = mapped_column()
    signature_valid: Mapped[bool | None] = mapped_column(Boolean)
    processed: Mapped[bool] = mapped_column(Boolean, default=False)
    occurred_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    provider_sequence: Mapped[str | None] = mapped_column(String(100))


class AdminUser(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "admin_users"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), unique=True
    )
    role: Mapped[str] = mapped_column(String(40))


class AdminLog(UUIDPrimaryKey, Base):
    __tablename__ = "admin_logs"

    admin_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("admin_users.id")
    )
    action: Mapped[str] = mapped_column(String(100))
    target_type: Mapped[str] = mapped_column(String(60))
    target_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    details: Mapped[dict] = mapped_column(JSONB, default=dict)


class NewsArticle(UUIDPrimaryKey, TimestampMixin, Base):
    """Multilingual gaming news article with operator-controlled publication."""

    __tablename__ = "news_articles"
    __table_args__ = (
        UniqueConstraint("slug"),
        CheckConstraint("category IN ('game_update','new_release','esports','promotion','platform')", name="news_article_category_valid"),
        CheckConstraint("status IN ('draft','published')", name="news_article_status_valid"),
        Index("ix_news_articles_status_publish", "status", "publish_at", "published_at"),
        Index("ix_news_articles_category", "category"),
    )

    slug: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    game_slug: Mapped[str | None] = mapped_column(String(80))
    cover_image_url: Mapped[str | None] = mapped_column(String(1000))
    featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="draft", nullable=False)
    publish_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc), nullable=False,
    )
    title_uz: Mapped[str] = mapped_column(String(180), nullable=False)
    title_ru: Mapped[str] = mapped_column(String(180), nullable=False)
    title_en: Mapped[str] = mapped_column(String(180), nullable=False)
    excerpt_uz: Mapped[str] = mapped_column(String(400), nullable=False)
    excerpt_ru: Mapped[str] = mapped_column(String(400), nullable=False)
    excerpt_en: Mapped[str] = mapped_column(String(400), nullable=False)
    body_uz: Mapped[str] = mapped_column(Text, nullable=False)
    body_ru: Mapped[str] = mapped_column(Text, nullable=False)
    body_en: Mapped[str] = mapped_column(Text, nullable=False)


class SupportTicket(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "support_tickets"
    __table_args__ = (
        Index("ix_support_tickets_user_created", "user_id", "created_at"),
        CheckConstraint(
            "status IN ('open', 'in_progress', 'waiting_customer', 'closed')",
            name="support_ticket_status_valid",
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    order_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"))
    demo_order_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("demo_orders.id")
    )
    status: Mapped[str] = mapped_column(String(30), default="open")
    subject: Mapped[str] = mapped_column(String(160))
    message: Mapped[str] = mapped_column(Text)


class SupportTicketMessage(UUIDPrimaryKey, Base):
    __tablename__ = "support_ticket_messages"
    __table_args__ = (
        Index("ix_support_ticket_messages_ticket_created", "ticket_id", "created_at"),
        CheckConstraint(
            "(author_role = 'customer' AND author_user_id IS NOT NULL AND author_admin_user_id IS NULL) "
            "OR (author_role = 'operator' AND author_user_id IS NULL AND author_admin_user_id IS NOT NULL)",
            name="support_ticket_message_author_valid",
        ),
    )

    ticket_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("support_tickets.id")
    )
    author_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    author_admin_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("admin_users.id")
    )
    author_role: Mapped[str] = mapped_column(String(20), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class SystemSetting(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "system_settings"

    key: Mapped[str] = mapped_column(String(100), unique=True)
    value: Mapped[str] = mapped_column(Text)


class DemoOrder(UUIDPrimaryKey, TimestampMixin, Base):
    """A persisted preview order; it never represents a payment or real top-up."""

    __tablename__ = "demo_orders"
    __table_args__ = (
        UniqueConstraint("order_number"),
        CheckConstraint("total_uzs > 0", name="total_positive"),
        Index("ix_demo_orders_user_id", "user_id"),
    )

    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    order_number: Mapped[str] = mapped_column(String(24), nullable=False)
    game_slug: Mapped[str] = mapped_column(String(80), nullable=False)
    game_name: Mapped[str] = mapped_column(String(120), nullable=False)
    package_id: Mapped[str] = mapped_column(String(100), nullable=False)
    package_name: Mapped[str] = mapped_column(String(160), nullable=False)
    account_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    contact_phone: Mapped[str | None] = mapped_column(String(32))
    contact_email: Mapped[str | None] = mapped_column(String(320))
    payment_method: Mapped[str] = mapped_column(String(20), nullable=False)
    total_uzs: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="demo_created", nullable=False)
    language: Mapped[str] = mapped_column(String(2), default="uz", nullable=False)
