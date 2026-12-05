"""Build a private, read-only activity timeline for persisted demo orders."""
from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities import AdminLog, DemoOrder


def build_demo_order_timelines(
    orders: Iterable[DemoOrder], logs: Iterable[AdminLog]
) -> dict[str, list[dict[str, str | None]]]:
    """Combine order creation timestamps with recorded operator status changes."""
    logs_by_order: dict[str, list[AdminLog]] = defaultdict(list)
    for log in logs:
        if log.target_id is not None and log.action == "demo_order_status_changed":
            logs_by_order[str(log.target_id)].append(log)

    timelines: dict[str, list[dict[str, str | None]]] = {}
    for order in orders:
        order_id = str(order.id)
        events: list[dict[str, str | None]] = [
            {
                "type": "created",
                "from_status": None,
                "to_status": "demo_created",
                "at": order.created_at.isoformat(),
            }
        ]
        for log in logs_by_order.get(order_id, []):
            details = log.details if isinstance(log.details, dict) else {}
            changed_at = details.get("changed_at")
            previous = details.get("from")
            current = details.get("to")
            # Older or malformed audit rows are ignored rather than breaking history.
            if not isinstance(changed_at, str) or not isinstance(current, str):
                continue
            events.append(
                {
                    "type": "status_changed",
                    "from_status": previous if isinstance(previous, str) else None,
                    "to_status": current,
                    "at": changed_at,
                }
            )
        events.sort(key=lambda event: event["at"] or "")
        timelines[order_id] = events
    return timelines


async def load_demo_order_timelines(
    session: AsyncSession, orders: list[DemoOrder]
) -> dict[str, list[dict[str, str | None]]]:
    """Load only audit rows belonging to the supplied, already-authorized orders."""
    if not orders:
        return {}
    order_ids = [order.id for order in orders]
    result = await session.execute(
        select(AdminLog).where(
            AdminLog.target_type == "demo_order",
            AdminLog.action == "demo_order_status_changed",
            AdminLog.target_id.in_(order_ids),
        )
    )
    return build_demo_order_timelines(orders, result.scalars().all())
