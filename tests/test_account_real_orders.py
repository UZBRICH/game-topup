import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from app.api import account_real_orders


def test_real_order_progress_is_scoped_and_hides_supplier_internals(monkeypatch):
    owner_id = uuid4()
    other_owner_id = uuid4()
    order_id = uuid4()
    item_id = uuid4()
    order = SimpleNamespace(
        id=order_id,
        user_id=owner_id,
        status="processing",
        total_uzs=25000,
        created_at=datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc),
    )
    item = SimpleNamespace(
        id=item_id,
        order_id=order_id,
        product_name_snapshot="PUBG Mobile 325 UC",
        quantity=1,
    )
    fulfillment = SimpleNamespace(
        status="review_required",
        supplier_id=uuid4(),
        provider_order_id="PRIVATE-SUPPLIER-REF",
        supplier_request_key="PRIVATE-REQUEST-KEY",
    )

    class FakeResult:
        def __init__(self, scalar_rows=None, rows=None):
            self.scalar_rows = scalar_rows or []
            self.rows = rows or []

        def scalars(self):
            return self

        def all(self):
            return self.scalar_rows

    class FakeItemResult:
        def all(self):
            return [(item, fulfillment)]

    class FakeSession:
        def __init__(self):
            self.order_statement = None

        async def execute(self, statement):
            if statement.column_descriptions[0]["entity"] is account_real_orders.Order:
                self.order_statement = statement
                return FakeResult(scalar_rows=[order])
            return FakeItemResult()

    session = FakeSession()

    class FakeSessionContext:
        async def __aenter__(self):
            return session

        async def __aexit__(self, exc_type, exc, traceback):
            return False

    monkeypatch.setattr(account_real_orders, "SessionLocal", FakeSessionContext)
    response = asyncio.run(account_real_orders.my_real_orders({"user_id": owner_id}))

    assert owner_id in session.order_statement.compile().params.values()
    assert other_owner_id not in session.order_statement.compile().params.values()
    assert len(response["orders"]) == 1
    saved = response["orders"][0]
    assert saved["order_id"] == str(order_id)
    assert saved["status"] == "processing"
    assert saved["items"][0]["name"] == "PUBG Mobile 325 UC"
    assert saved["items"][0]["fulfillment_statuses"] == ["review_required"]
    serialized = str(response)
    assert "supplier_id" not in serialized
    assert "provider_order_id" not in serialized
    assert "PRIVATE-SUPPLIER-REF" not in serialized
    assert "PRIVATE-REQUEST-KEY" not in serialized
