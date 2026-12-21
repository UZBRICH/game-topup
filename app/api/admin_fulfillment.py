"""Operator-only visibility and manual-review controls for fulfilment queue items."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select

from app.core.errors import DomainError
from app.database import SessionLocal
from app.models.entities import Fulfillment, Order, OrderItem, Product, Supplier
from app.models.enums import FulfillmentStatus
from app.services.account_access import require_operator
from app.services.fulfillment.operator import mark_fulfillment_for_manual_review

router = APIRouter(prefix="/api/admin/fulfillments", tags=["admin-fulfillment"])
Operator = dict


class ReviewRequest(BaseModel):
    reason: str = Field(min_length=1, max_length=500)


@router.get("")
async def list_fulfillments(
    _: Operator = Depends(require_operator),
    status: FulfillmentStatus | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=100_000),
) -> dict:
    async with SessionLocal() as session:
        query = (
            select(Fulfillment, Order, OrderItem, Product, Supplier)
            .join(OrderItem, OrderItem.id == Fulfillment.order_item_id)
            .join(Order, Order.id == OrderItem.order_id)
            .join(Product, Product.id == OrderItem.product_id)
            .outerjoin(Supplier, Supplier.id == Fulfillment.supplier_id)
        )
        count_query = select(func.count(Fulfillment.id))
        if status:
            query = query.where(Fulfillment.status == status.value)
            count_query = count_query.where(Fulfillment.status == status.value)
        total = int(await session.scalar(count_query) or 0)
        rows = (
            await session.execute(
                query.order_by(desc(Fulfillment.created_at), desc(Fulfillment.id))
                .offset(offset)
                .limit(limit)
            )
        ).all()
        return {
            "total": total,
            "limit": limit,
            "offset": offset,
            "items": [
                {
                    "id": str(fulfillment.id),
                    "order_id": str(order.id),
                    "order_status": order.status,
                    "game_package": product.name,
                    "quantity": item.quantity,
                    "supplier": supplier.name if supplier else None,
                    "status": fulfillment.status,
                    "attempt_group": fulfillment.attempt_group,
                    "created_at": fulfillment.created_at.isoformat(),
                    "updated_at": fulfillment.updated_at.isoformat(),
                }
                for fulfillment, order, item, product, supplier in rows
            ],
        }


@router.post("/{fulfillment_id}/review")
async def flag_fulfillment_for_review(
    fulfillment_id: uuid.UUID,
    payload: ReviewRequest,
    operator: Operator = Depends(require_operator),
) -> dict:
    async with SessionLocal() as session:
        try:
            fulfillment = await mark_fulfillment_for_manual_review(
                session,
                fulfillment_id=fulfillment_id,
                admin_user_id=uuid.UUID(str(operator["admin_user_id"])),
                reason=payload.reason,
            )
            await session.commit()
        except DomainError as exc:
            await session.rollback()
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
        return {
            "id": str(fulfillment.id),
            "status": fulfillment.status,
            "message": "Flagged for operator review; no supplier action was performed.",
        }
