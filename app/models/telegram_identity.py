"""Verified Telegram identity linked to a Game Top-Up user account."""
from datetime import datetime
from sqlalchemy import BigInteger, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class TelegramIdentity(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "telegram_identities"
    __table_args__ = (
        UniqueConstraint("telegram_user_id", name="uq_telegram_identities_telegram_user_id"),
        UniqueConstraint("phone_number", name="uq_telegram_identities_phone_number"),
    )

    user_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True)
    telegram_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    phone_number: Mapped[str] = mapped_column(String(32), nullable=False)
    telegram_username: Mapped[str | None] = mapped_column(String(64))
    phone_verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
