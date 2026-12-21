"""Auditable operator review actions for local fulfilment queue records."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import DomainError
from app.models.entities import AdminLog, AdminUser, Fulfillment


async def mark_fulfillment_for_manual_review(
    session: AsyncSession,
    *,
    fulfillment_id: uuid.UUID,
    admin_user_id: uuid.UUID,
    reason: str,
) -> Fulfillment:
    """Flag a queued item for human review; never claim supplier completion."""
    clean_reason = reason.strip()
    if not clean_reason or len(clean_reason) > 500:
        raise DomainError(
            "invalid_review_reason",
            "A review reason between 1 and 500 characters is required",
            status_code=422,
        )

    fulfillment = await session.scalar(
        select(Fulfillment)
        .where(Fulfillment.id == fulfillment_id)
        .with_for_update()
    )
    if fulfillment is None:
        raise DomainError(
            "fulfillment_not_found", "Fulfillment was not found", status_code=404
        )
    if fulfillment.status != "queued":
        raise DomainError(
            "fulfillment_not_reviewable",
            "Only queued fulfilments can be flagged for manual review",
            status_code=409,
        )

    admin = await session.get(AdminUser, admin_user_id)
    if admin is None:
        raise DomainError(
            "operator_not_found", "Operator access required", status_code=403
        )

    fulfillment.status = "review_required"
    session.add(
        AdminLog(
            admin_user_id=admin.id,
            action="fulfillment_flagged_for_review",
            target_type="fulfillment",
            target_id=fulfillment.id,
            details={
                "reason": clean_reason,
                "from": "queued",
                "to": "review_required",
                "changed_at": datetime.now(timezone.utc).isoformat(),
            },
        )
    )
    await session.flush()
    return fulfillment
