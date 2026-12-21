"""Create an idempotent, local fulfillment queue for verified-paid orders.

This module deliberately does not call suppliers or send game credits. A future,
separately approved supplier adapter may consume these queued records after
merchant/payment verification and supplier onboarding are complete.
"""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import DomainError
from app.models.entities import (
    Fulfillment,
    Order,
    OrderItem,
    Supplier,
    SupplierProduct,
)
from app.services.orders.state import validate_order_transition


async def queue_paid_order_fulfillments(
    session: AsyncSession, *, order_id: uuid.UUID
) -> list[Fulfillment]:
    """Queue each item of a paid order exactly once.

    The caller owns the transaction and must commit or roll it back. The order
    must already be marked paid by a separately authenticated payment-confirmation
    flow; this function never marks payments or orders as paid.
    """
    order = await session.scalar(
        select(Order).where(Order.id == order_id).with_for_update()
    )
    if order is None:
        raise DomainError("order_not_found", "Order was not found", status_code=404)
    if order.status not in {"paid", "processing"}:
        raise DomainError(
            "order_not_paid",
            "Fulfillment can only be queued after verified payment",
            status_code=409,
        )

    items_result = await session.execute(
        select(OrderItem)
        .where(OrderItem.order_id == order.id)
        .order_by(OrderItem.id)
        .with_for_update()
    )
    items = items_result.scalars().all()
    if not items:
        raise DomainError(
            "order_has_no_items", "Order has no items to fulfill", status_code=409
        )

    # Validate the entire order before adding any new rows. If a later item has
    # no approved mapping, callers cannot accidentally commit a partial queue
    # merely because they caught the domain error inside their transaction.
    planned: list[tuple[OrderItem, Fulfillment | None, SupplierProduct | None]] = []
    for item in items:
        existing = await session.scalar(
            select(Fulfillment).where(
                Fulfillment.order_item_id == item.id,
                Fulfillment.attempt_group == 1,
            )
        )
        if existing is not None:
            planned.append((item, existing, None))
            continue

        if not item.supplier_sku_snapshot:
            raise DomainError(
                "supplier_sku_missing",
                "Order item has no approved supplier SKU; operator review is required",
                status_code=409,
            )

        supplier_product = await session.scalar(
            select(SupplierProduct)
            .join(Supplier, Supplier.id == SupplierProduct.supplier_id)
            .where(
                SupplierProduct.product_id == item.product_id,
                SupplierProduct.supplier_sku == item.supplier_sku_snapshot,
                SupplierProduct.is_active.is_(True),
                Supplier.is_active.is_(True),
            )
            .order_by(SupplierProduct.cost_uzs.asc(), Supplier.id.asc())
            .limit(1)
        )
        if supplier_product is None:
            raise DomainError(
                "active_supplier_unavailable",
                "No active approved supplier mapping exists for this item",
                status_code=409,
            )
        planned.append((item, None, supplier_product))

    queued: list[Fulfillment] = []
    for item, existing, supplier_product in planned:
        if existing is not None:
            queued.append(existing)
            continue

        assert supplier_product is not None
        request_key = f"fulfillment:order:{order.id}:item:{item.id}:attempt:1"
        fulfillment = Fulfillment(
            order_item_id=item.id,
            supplier_id=supplier_product.supplier_id,
            attempt_group=1,
            supplier_request_key=request_key,
            status="queued",
        )
        session.add(fulfillment)
        queued.append(fulfillment)

    if order.status == "paid":
        validate_order_transition(order.status, "processing")
        order.status = "processing"

    await session.flush()
    return queued
