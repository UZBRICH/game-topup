"""Customer-owned real-order progress without supplier internals."""
from fastapi import APIRouter, Depends
from sqlalchemy import desc, select

from app.database import SessionLocal
from app.models.entities import Fulfillment, Order, OrderItem
from app.services.account_access import require_account

router = APIRouter(prefix="/api/account", tags=["account-orders"])


@router.get("/real-orders")
async def my_real_orders(account: dict = Depends(require_account)) -> dict:
    """Return only the signed-in customer's real orders and safe progress states."""
    async with SessionLocal() as session:
        result = await session.execute(
            select(Order)
            .where(Order.user_id == account["user_id"])
            .order_by(desc(Order.created_at))
            .limit(100)
        )
        orders = result.scalars().all()
        if not orders:
            return {"orders": []}

        order_ids = [order.id for order in orders]
        item_rows = await session.execute(
            select(OrderItem, Fulfillment)
            .outerjoin(Fulfillment, Fulfillment.order_item_id == OrderItem.id)
            .where(OrderItem.order_id.in_(order_ids))
            .order_by(OrderItem.id, Fulfillment.attempt_group)
        )

        items_by_order: dict[str, list[dict]] = {str(order_id): [] for order_id in order_ids}
        item_map: dict[str, dict] = {}
        for item, fulfillment in item_rows.all():
            item_key = str(item.id)
            saved = item_map.get(item_key)
            if saved is None:
                saved = {
                    "name": item.product_name_snapshot,
                    "quantity": item.quantity,
                    "fulfillment_statuses": [],
                }
                item_map[item_key] = saved
                items_by_order[str(item.order_id)].append(saved)
            if fulfillment is not None and fulfillment.status not in saved["fulfillment_statuses"]:
                saved["fulfillment_statuses"].append(fulfillment.status)

        return {
            "orders": [
                {
                    "order_id": str(order.id),
                    "status": order.status,
                    "total_uzs": order.total_uzs,
                    "created_at": order.created_at.isoformat(),
                    "items": [
                        {
                            **item,
                            "fulfillment_statuses": item["fulfillment_statuses"]
                            or ["not_queued"],
                        }
                        for item in items_by_order[str(order.id)]
                    ],
                }
                for order in orders
            ]
        }
