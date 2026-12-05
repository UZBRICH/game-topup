"""Private order history for the currently authenticated customer."""
from fastapi import APIRouter, Depends
from sqlalchemy import desc, select

from app.database import SessionLocal
from app.models.entities import DemoOrder
from app.services.orders.demo_timeline import load_demo_order_timelines
from app.services.account_access import require_account

router = APIRouter(prefix="/api/account", tags=["account-orders"])


@router.get("/orders")
async def my_orders(account: dict = Depends(require_account)) -> dict:
    async with SessionLocal() as session:
        result = await session.execute(
            select(DemoOrder)
            .where(DemoOrder.user_id == account["user_id"])
            .order_by(desc(DemoOrder.created_at))
            .limit(100)
        )
        orders = result.scalars().all()
        timelines = await load_demo_order_timelines(session, orders)
        return {
            "orders": [
                {
                    "order_number": order.order_number,
                    "game": order.game_name,
                    "package": order.package_name,
                    "account": order.account_data,
                    "total_uzs": order.total_uzs,
                    "status": order.status,
                    "payment_method": order.payment_method,
                    "created_at": order.created_at.isoformat(),
                    "timeline": timelines.get(str(order.id), []),
                    "demo": True,
                }
                for order in orders
            ]
        }
