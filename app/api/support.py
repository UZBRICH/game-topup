"""Private customer support tickets and conversation history."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, func, select

from app.database import SessionLocal
from app.models.entities import DemoOrder, SupportTicket, SupportTicketMessage
from app.services.account_access import require_account

router = APIRouter(prefix="/api/support", tags=["support"])


class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject: str = Field(min_length=3, max_length=160)
    message: str = Field(min_length=10, max_length=3000)
    order_number: str | None = Field(default=None, max_length=24)


class TicketMessageCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: str = Field(min_length=1, max_length=3000)


@router.get("/tickets")
async def my_support_tickets(account: dict = Depends(require_account)) -> dict:
    async with SessionLocal() as session:
        result = await session.execute(
            select(SupportTicket)
            .where(SupportTicket.user_id == account["user_id"])
            .order_by(desc(SupportTicket.created_at))
            .limit(50)
        )
        tickets = result.scalars().all()
        if not tickets:
            return {"tickets": []}
        ids = [ticket.id for ticket in tickets]
        message_result = await session.execute(
            select(SupportTicketMessage)
            .where(SupportTicketMessage.ticket_id.in_(ids))
            .order_by(SupportTicketMessage.created_at.asc())
        )
        grouped = {str(ticket.id): [] for ticket in tickets}
        for message in message_result.scalars().all():
            grouped[str(message.ticket_id)].append(message)
        return {
            "tickets": [
                {
                    "id": str(ticket.id),
                    "subject": ticket.subject,
                    "status": ticket.status,
                    "created_at": ticket.created_at.isoformat(),
                    "messages": [
                        {"role": item.author_role, "message": item.body,
                         "created_at": item.created_at.isoformat()}
                        for item in grouped[str(ticket.id)]
                    ],
                }
                for ticket in tickets
            ]
        }


@router.post("/tickets", status_code=201)
async def create_support_ticket(
    payload: TicketCreate, account: dict = Depends(require_account)
) -> dict:
    subject, message = payload.subject.strip(), payload.message.strip()
    if len(subject) < 3 or len(message) < 10:
        raise HTTPException(status_code=422, detail="Subject or message is too short")
    async with SessionLocal() as session:
        recent_tickets = await session.scalar(
            select(func.count(SupportTicket.id)).where(
                SupportTicket.user_id == account["user_id"],
                SupportTicket.created_at >= datetime.now(timezone.utc) - timedelta(hours=1),
            )
        ) or 0
        if recent_tickets >= 5:
            raise HTTPException(status_code=429, detail="Support request limit reached. Try again later.")

        demo_order_id = None
        if payload.order_number and payload.order_number.strip():
            result = await session.execute(
                select(DemoOrder).where(
                    DemoOrder.order_number == payload.order_number.strip().upper(),
                    DemoOrder.user_id == account["user_id"],
                )
            )
            order = result.scalar_one_or_none()
            if order is None:
                raise HTTPException(status_code=404, detail="Related order not found")
            demo_order_id = order.id
        ticket = SupportTicket(
            user_id=account["user_id"], demo_order_id=demo_order_id,
            status="open", subject=subject, message=message,
        )
        session.add(ticket)
        await session.flush()
        session.add(SupportTicketMessage(
            ticket_id=ticket.id, author_user_id=account["user_id"],
            author_role="customer", body=message,
        ))
        await session.commit()
        await session.refresh(ticket)
        return {"id": str(ticket.id), "subject": ticket.subject, "status": ticket.status}



@router.post("/tickets/{ticket_id}/messages", status_code=201)
async def reply_to_own_ticket(
    ticket_id: UUID,
    payload: TicketMessageCreate,
    account: dict = Depends(require_account),
) -> dict:
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message cannot be empty")
    async with SessionLocal() as session:
        result = await session.execute(
            select(SupportTicket).where(
                SupportTicket.id == ticket_id,
                SupportTicket.user_id == account["user_id"],
            )
        )
        ticket = result.scalar_one_or_none()
        if ticket is None:
            raise HTTPException(status_code=404, detail="Support request not found")
        if ticket.status == "closed":
            raise HTTPException(status_code=409, detail="This support request is closed")
        recent_replies = await session.scalar(
            select(func.count(SupportTicketMessage.id)).where(
                SupportTicketMessage.author_user_id == account["user_id"],
                SupportTicketMessage.created_at >= datetime.now(timezone.utc) - timedelta(hours=1),
            )
        ) or 0
        if recent_replies >= 10:
            raise HTTPException(status_code=429, detail="Reply limit reached. Try again later.")
        session.add(SupportTicketMessage(
            ticket_id=ticket.id,
            author_user_id=account["user_id"],
            author_role="customer",
            body=message,
        ))
        ticket.status = "open"
        await session.commit()
        return {"id": str(ticket.id), "status": ticket.status}
