"""Operator-only aggregate analytics for clearly labelled demo orders."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import distinct, func, select

from app.database import SessionLocal
from app.models.entities import DemoOrder
from app.services.account_access import require_operator

router = APIRouter(prefix="/api/admin/analytics", tags=["admin-analytics"])
Operator = dict


@router.get("")
async def demo_order_analytics(_: Operator = Depends(require_operator)) -> dict:
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=30)
    daily_since = now - timedelta(days=13)

    async with SessionLocal() as session:
        total = await session.scalar(select(func.count(DemoOrder.id))) or 0
        recent = await session.scalar(
            select(func.count(DemoOrder.id)).where(DemoOrder.created_at >= since)
        ) or 0
        sample_value = await session.scalar(
            select(func.coalesce(func.sum(DemoOrder.total_uzs), 0)).where(
                DemoOrder.created_at >= since
            )
        ) or 0
        customers = await session.scalar(
            select(func.count(distinct(DemoOrder.user_id))).where(
                DemoOrder.created_at >= since, DemoOrder.user_id.is_not(None)
            )
        ) or 0
        guests = await session.scalar(
            select(func.count(DemoOrder.id)).where(
                DemoOrder.created_at >= since, DemoOrder.user_id.is_(None)
            )
        ) or 0

        games_result = await session.execute(
            select(DemoOrder.game_slug, DemoOrder.game_name, func.count(DemoOrder.id).label("orders"))
            .where(DemoOrder.created_at >= since)
            .group_by(DemoOrder.game_slug, DemoOrder.game_name)
            .order_by(func.count(DemoOrder.id).desc())
        )
        statuses_result = await session.execute(
            select(DemoOrder.status, func.count(DemoOrder.id).label("orders"))
            .where(DemoOrder.created_at >= since)
            .group_by(DemoOrder.status)
            .order_by(func.count(DemoOrder.id).desc())
        )
        daily_result = await session.execute(
            select(func.date_trunc("day", DemoOrder.created_at).label("day"),
                   func.count(DemoOrder.id).label("orders"))
            .where(DemoOrder.created_at >= daily_since)
            .group_by(func.date_trunc("day", DemoOrder.created_at))
            .order_by(func.date_trunc("day", DemoOrder.created_at))
        )

    return {
        "period_days": 30,
        "total_orders": int(total),
        "recent_orders": int(recent),
        "sample_order_value_uzs": int(sample_value),
        "registered_customers": int(customers),
        "guest_orders": int(guests),
        "games": [
            {"slug": slug, "name": name, "orders": int(count)}
            for slug, name, count in games_result.all()
        ],
        "statuses": [
            {"status": status, "orders": int(count)}
            for status, count in statuses_result.all()
        ],
        "daily": [
            {"date": day.date().isoformat(), "orders": int(count)}
            for day, count in daily_result.all()
        ],
        "demo": True,
    }
