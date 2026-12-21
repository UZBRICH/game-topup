import uuid

import pytest
from sqlalchemy import select

from app.core.errors import DomainError
from app.models.entities import (
    AdminLog,
    AdminUser,
    Fulfillment,
    Game,
    Order,
    OrderItem,
    Product,
    Supplier,
    SupplierProduct,
    User,
)
from app.services.fulfillment.operator import mark_fulfillment_for_manual_review
from app.services.fulfillment.queue import queue_paid_order_fulfillments


async def make_queued_fulfillment(session):
    user = User(preferred_language="uz")
    admin_owner = User(preferred_language="uz")
    game = Game(slug=f"operator-game-{uuid.uuid4()}", is_active=True)
    supplier = Supplier(name="Review supplier", code=f"review-{uuid.uuid4()}", is_active=True)
    session.add_all([user, admin_owner, game, supplier])
    await session.flush()
    admin = AdminUser(user_id=admin_owner.id, role="operator")
    session.add(admin)
    product = Product(
        game_id=game.id,
        sku=f"operator-sku-{uuid.uuid4()}",
        name="Operator test package",
        price_uzs=1000,
        is_active=True,
    )
    session.add(product)
    await session.flush()
    order = Order(
        user_id=user.id,
        idempotency_key=f"operator-order:{uuid.uuid4()}",
        status="paid",
        total_uzs=1000,
    )
    session.add(order)
    await session.flush()
    item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot=product.name,
        unit_price_uzs=1000,
        quantity=1,
        supplier_sku_snapshot="OP-SKU",
    )
    session.add(item)
    await session.flush()
    session.add(
        SupplierProduct(
            supplier_id=supplier.id,
            product_id=product.id,
            supplier_sku="OP-SKU",
            cost_uzs=800,
            is_active=True,
        )
    )
    await session.flush()
    queued = await queue_paid_order_fulfillments(session, order_id=order.id)
    return queued[0], admin


@pytest.mark.asyncio
async def test_operator_can_flag_queued_fulfillment_and_audit_it(isolated_session_factory):
    async with isolated_session_factory() as session:
        async with session.begin():
            fulfillment, admin = await make_queued_fulfillment(session)
            result = await mark_fulfillment_for_manual_review(
                session,
                fulfillment_id=fulfillment.id,
                admin_user_id=admin.id,
                reason="Supplier mapping needs a human check",
            )
            assert result.status == "review_required"
            log = await session.scalar(
                select(AdminLog).where(AdminLog.target_id == fulfillment.id)
            )
            assert log is not None
            assert log.action == "fulfillment_flagged_for_review"
            assert log.details["reason"] == "Supplier mapping needs a human check"


@pytest.mark.asyncio
async def test_operator_review_rejects_already_reviewed_item(isolated_session_factory):
    async with isolated_session_factory() as session:
        async with session.begin():
            fulfillment, admin = await make_queued_fulfillment(session)
            fulfillment.status = "review_required"
            with pytest.raises(DomainError) as error:
                await mark_fulfillment_for_manual_review(
                    session,
                    fulfillment_id=fulfillment.id,
                    admin_user_id=admin.id,
                    reason="Second review",
                )
            assert error.value.code == "fulfillment_not_reviewable"


@pytest.mark.asyncio
async def test_operator_review_requires_reason(isolated_session_factory):
    async with isolated_session_factory() as session:
        async with session.begin():
            fulfillment, admin = await make_queued_fulfillment(session)
            with pytest.raises(DomainError) as error:
                await mark_fulfillment_for_manual_review(
                    session,
                    fulfillment_id=fulfillment.id,
                    admin_user_id=admin.id,
                    reason="   ",
                )
            assert error.value.code == "invalid_review_reason"
