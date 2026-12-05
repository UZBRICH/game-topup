from sqlalchemy import DateTime

from app.models.base import Base
from app.models.entities import WebhookEvent


def test_all_models_import_and_register_metadata() -> None:
    assert "webhook_events" in Base.metadata.tables
    assert "orders" in Base.metadata.tables
    assert "demo_orders" in Base.metadata.tables


def test_webhook_occurred_at_is_timezone_aware_datetime_column() -> None:
    column = WebhookEvent.__table__.c.occurred_at

    assert isinstance(column.type, DateTime)
    assert column.type.timezone is True
    assert column.nullable is True
