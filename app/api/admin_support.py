"""Operator-only support inbox and replies."""
from __future__ import annotations

from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, select

from app.database import SessionLocal
from app.models.entities import AdminLog, SupportTicket, SupportTicketMessage
from app.services.account_access import require_operator

router = APIRouter(prefix="/api/admin/support", tags=["admin-support"])
Operator = dict


class SupportReply(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: str = Field(min_length=1, max_length=3000)


class SupportStatus(BaseModel):
    status: Literal["open", "in_progress", "waiting_customer", "closed"]


@router.get("/tickets")
async def support_inbox(_: Operator = Depends(require_operator)) -> dict:
    async with SessionLocal() as session:
        result = await session.execute(
            select(SupportTicket).order_by(desc(SupportTicket.created_at)).limit(100)
        )
        tickets = result.scalars().all()
        if not tickets:
            return {"tickets": []}
        ids = [ticket.id for ticket in tickets]
        messages_result = await session.execute(
            select(SupportTicketMessage)
            .where(SupportTicketMessage.ticket_id.in_(ids))
            .order_by(SupportTicketMessage.created_at.asc())
        )
        grouped = {str(ticket.id): [] for ticket in tickets}
        for message in messages_result.scalars().all():
            grouped[str(message.ticket_id)].append(message)
        return {"tickets": [
            {
                "id": str(ticket.id), "subject": ticket.subject, "status": ticket.status,
                "user_id": str(ticket.user_id), "created_at": ticket.created_at.isoformat(),
                "messages": [
                    {"role": message.author_role, "message": message.body,
                     "created_at": message.created_at.isoformat()}
                    for message in grouped[str(ticket.id)]
                ],
            }
            for ticket in tickets
        ]}


@router.post("/tickets/{ticket_id}/messages", status_code=201)
async def reply_to_ticket(
    ticket_id: UUID, payload: SupportReply,
    operator: Operator = Depends(require_operator),
) -> dict:
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message cannot be empty")
    async with SessionLocal() as session:
        ticket = await session.get(SupportTicket, ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail="Support request not found")
        if ticket.status == "closed":
            raise HTTPException(status_code=409, detail="This support request is closed")
        admin_id = operator["admin_user_id"]
        session.add(SupportTicketMessage(
            ticket_id=ticket.id, author_admin_user_id=admin_id,
            author_role="operator", body=message,
        ))
        ticket.status = "waiting_customer"
        session.add(AdminLog(
            admin_user_id=admin_id, action="support_ticket_replied",
            target_type="support_ticket", target_id=ticket.id,
            details={"status": "waiting_customer"},
        ))
        await session.commit()
        return {"id": str(ticket.id), "status": ticket.status}


@router.patch("/tickets/{ticket_id}/status")
async def update_ticket_status(
    ticket_id: UUID, payload: SupportStatus,
    operator: Operator = Depends(require_operator),
) -> dict:
    async with SessionLocal() as session:
        ticket = await session.get(SupportTicket, ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail="Support request not found")
        previous = ticket.status
        if previous == payload.status:
            return {"id": str(ticket.id), "status": ticket.status}
        ticket.status = payload.status
        session.add(AdminLog(
            admin_user_id=operator["admin_user_id"],
            action="support_ticket_status_changed", target_type="support_ticket",
            target_id=ticket.id, details={"from": previous, "to": payload.status},
        ))
        await session.commit()
        return {"id": str(ticket.id), "status": ticket.status}
