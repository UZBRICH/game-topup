import uuid

import pytest
from sqlalchemy import select

from app.core.errors import DomainError
from app.models.entities import (
    Fulfillment,
    Game,
    Order,
    OrderItem,
    Product,
    Supplier,
    SupplierProduct,
    User,
)
from app.services.fulfillment.queue import queue_paid_order_fulfillments


async def create_paid_order(session, *, status: str = "paid"):
    user = User(preferred_language="uz")
    game = Game(slug=f"game-{uuid.uuid4()}", is_active=True)
    supplier = Supplier(name="Demo supplier", code=f"demo-{uuid.uuid4()}", is_active=True)
    session.add_all([user, game, supplier])
    await session.flush()

    product = Product(
        game_id=game.id,
        sku=f"sku-{uuid.uuid4()}",
        name="Demo package",
        price_uzs=10_000,
        is_active=True,
    )
    session.add(product)
    await session.flush()

    order = Order(
        user_id=user.id,
        idempotency_key=f"order:{uuid.uuid4()}",
        status=status,
        total_uzs=10_000,
    )
    session.add(order)
    await session.flush()

    item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot=product.name,
        unit_price_uzs=10_000,
        quantity=1,
        supplier_sku_snapshot="DEMO-SKU-1",
    )
    session.add(item)
    await session.flush()

    mapping = SupplierProduct(
        supplier_id=supplier.id,
        product_id=product.id,
        supplier_sku="DEMO-SKU-1",
        cost_uzs=8_000,
        is_active=True,
    )
    session.add(mapping)
    await session.flush()
    return order, item, supplier


@pytest.mark.asyncio
async def test_queue_requires_order_to_be_paid(isolated_session_factory):
    async with isolated_session_factory() as session:
        async with session.begin():
            order, _, _ = await create_paid_order(session, status="awaiting_payment")
            with pytest.raises(DomainError) as error:
                await queue_paid_order_fulfillments(session, order_id=order.id)
            assert error.value.code == "order_not_paid"


@pytest.mark.asyncio
async def test_queue_creates_one_row_per_item_and_moves_order_to_processing(
    isolated_session_factory,
):
    async with isolated_session_factory() as session:
        async with session.begin():
            order, item, supplier = await create_paid_order(session)
            first = await queue_paid_order_fulfillments(session, order_id=order.id)
            second = await queue_paid_order_fulfillments(session, order_id=order.id)

            assert len(first) == 1
            assert len(second) == 1
            assert first[0].id == second[0].id
            assert first[0].order_item_id == item.id
            assert first[0].supplier_id == supplier.id
            assert first[0].status == "queued"
            assert first[0].supplier_request_key.startswith(
                f"fulfillment:order:{order.id}:item:{item.id}:"
            )
            assert order.status == "processing"


@pytest.mark.asyncio
async def test_queue_refuses_item_without_supplier_sku(isolated_session_factory):
    async with isolated_session_factory() as session:
        async with session.begin():
            order, item, _ = await create_paid_order(session)
            item.supplier_sku_snapshot = None

            with pytest.raises(DomainError) as error:
                await queue_paid_order_fulfillments(session, order_id=order.id)

            assert error.value.code == "supplier_sku_missing"
            assert order.status == "paid"
            assert await session.scalar(
                select(Fulfillment).where(Fulfillment.order_item_id == item.id)
            ) is None


@pytest.mark.asyncio
async def test_queue_refuses_when_no_active_supplier_mapping_exists(
    isolated_session_factory,
):
    async with isolated_session_factory() as session:
        async with session.begin():
            order, _, supplier = await create_paid_order(session)
            mapping = await session.scalar(
                select(SupplierProduct).where(
                    SupplierProduct.supplier_id == supplier.id
                )
            )
            mapping.is_active = False

            with pytest.raises(DomainError) as error:
                await queue_paid_order_fulfillments(session, order_id=order.id)

            assert error.value.code == "active_supplier_unavailable"


@pytest.mark.asyncio
async def test_queue_validates_all_items_before_creating_any_fulfillment(
    isolated_session_factory,
):
    async with isolated_session_factory() as session:
        async with session.begin():
            order, first_item, _ = await create_paid_order(session)
            first_product = await session.get(Product, first_item.product_id)
            second_product = Product(
                game_id=first_product.game_id,
                sku=f"second-sku-{uuid.uuid4()}",
                name="Unmapped package",
                price_uzs=5_000,
                is_active=True,
            )
            session.add(second_product)
            await session.flush()
            session.add(
                OrderItem(
                    order_id=order.id,
                    product_id=second_product.id,
                    product_name_snapshot=second_product.name,
                    unit_price_uzs=5_000,
                    quantity=1,
                    supplier_sku_snapshot="NO-MAPPING",
                )
            )
            await session.flush()

            with pytest.raises(DomainError) as error:
                await queue_paid_order_fulfillments(session, order_id=order.id)

            assert error.value.code == "active_supplier_unavailable"
            assert order.status == "paid"
            assert await session.scalar(
                select(Fulfillment).where(Fulfillment.order_item_id == first_item.id)
            ) is None
