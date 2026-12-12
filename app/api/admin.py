"""Operator-only preview order operations. No payment or supplier actions exist here."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import String, cast, desc, func, or_, select

from app.database import SessionLocal
from app.models.entities import AdminLog, AdminUser, DemoOrder
from app.services.account_access import require_operator
from app.services.orders.demo_timeline import load_demo_order_timelines
from app.services.orders.demo_status import can_transition_demo_order

router = APIRouter(prefix="/api/admin", tags=["admin-operator"])
Operator = dict


class OrderStatusUpdate(BaseModel):
    status: Literal["demo_created", "demo_reviewing", "demo_completed", "demo_cancelled"]


@router.get("/orders")
async def all_demo_orders(
    _: Operator = Depends(require_operator),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    q: str | None = Query(default=None, max_length=100),
    status: Literal["demo_created", "demo_reviewing", "demo_completed", "demo_cancelled"] | None = None,
) -> dict:
    filters = []
    if status:
        filters.append(DemoOrder.status == status)
    if q and q.strip():
        term = f"%{q.strip()}%"
        filters.append(or_(
            DemoOrder.order_number.ilike(term),
            DemoOrder.game_name.ilike(term),
            DemoOrder.package_name.ilike(term),
            DemoOrder.contact_phone.ilike(term),
            DemoOrder.contact_email.ilike(term),
            cast(DemoOrder.user_id, String).ilike(term),
            cast(DemoOrder.account_data, String).ilike(term),
        ))
    async with SessionLocal() as session:
        total = await session.scalar(
            select(func.count(DemoOrder.id)).where(*filters)
        ) or 0
        total_all = await session.scalar(select(func.count(DemoOrder.id))) or 0
        status_result = await session.execute(
            select(DemoOrder.status, func.count(DemoOrder.id)).group_by(DemoOrder.status)
        )
        status_counts = {key: int(value) for key, value in status_result.all()}
        result = await session.execute(
            select(DemoOrder).where(*filters)
            .order_by(desc(DemoOrder.created_at))
            .offset(offset).limit(limit)
        )
        orders = result.scalars().all()
        timelines = await load_demo_order_timelines(session, orders)
        return {
            "total": int(total),
            "total_all": int(total_all),
            "limit": limit,
            "offset": offset,
            "status_counts": status_counts,
            "orders": [
                {
                    "id": str(order.id),
                    "order_number": order.order_number,
                    "user_id": str(order.user_id) if order.user_id else None,
                    "game": order.game_name,
                    "package": order.package_name,
                    "account": order.account_data,
                    "phone": order.contact_phone,
                    "email": order.contact_email,
                    "total_uzs": order.total_uzs,
                    "status": order.status,
                    "payment_method": order.payment_method,
                    "created_at": order.created_at.isoformat(),
                    "timeline": timelines.get(str(order.id), []),
                }
                for order in orders
            ]
        }


@router.patch("/orders/{order_number}/status")
async def update_demo_order_status(
    order_number: str,
    payload: OrderStatusUpdate,
    operator: Operator = Depends(require_operator),
) -> dict:
    async with SessionLocal() as session:
        result = await session.execute(
            select(DemoOrder).where(DemoOrder.order_number == order_number.strip().upper())
        )
        order = result.scalar_one_or_none()
        if order is None:
            raise HTTPException(status_code=404, detail="Order not found")

        previous_status = order.status
        if previous_status == payload.status:
            return {"order_number": order.order_number, "status": order.status, "demo": True}
        if not can_transition_demo_order(previous_status, payload.status):
            raise HTTPException(
                status_code=409,
                detail=f"Demo order cannot move from {previous_status} to {payload.status}",
            )
        order.status = payload.status
        admin = await session.get(AdminUser, operator["admin_user_id"])
        if admin is None:
            raise HTTPException(status_code=403, detail="Operator access required")
        session.add(
            AdminLog(
                admin_user_id=admin.id,
                action="demo_order_status_changed",
                target_type="demo_order",
                target_id=order.id,
                details={
                    "order_number": order.order_number,
                    "from": previous_status,
                    "to": payload.status,
                    "changed_at": datetime.now(timezone.utc).isoformat(),
                },
            )
        )
        await session.commit()
        return {"order_number": order.order_number, "status": order.status, "demo": True}
