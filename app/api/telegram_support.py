"""Telegram Mini App access to the existing private support-ticket system."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Response

from app.api.support import (
    TicketCreate,
    TicketMessageCreate,
    create_support_ticket,
    my_support_tickets,
    reply_to_own_ticket,
)
from app.api.telegram_account import require_miniapp_account

router = APIRouter(prefix="/api/miniapp/support", tags=["miniapp-support"])
MiniAppAccount = dict


@router.get("/tickets")
async def miniapp_support_tickets(
    response: Response,
    account: MiniAppAccount = Depends(require_miniapp_account),
) -> dict:
    response.headers["Cache-Control"] = "private, no-store"
    return await my_support_tickets(account)


@router.post("/tickets", status_code=201)
async def miniapp_create_support_ticket(
    payload: TicketCreate,
    response: Response,
    account: MiniAppAccount = Depends(require_miniapp_account),
) -> dict:
    response.headers["Cache-Control"] = "private, no-store"
    return await create_support_ticket(payload, account)


@router.post("/tickets/{ticket_id}/messages", status_code=201)
async def miniapp_reply_to_support_ticket(
    ticket_id: UUID,
    payload: TicketMessageCreate,
    response: Response,
    account: MiniAppAccount = Depends(require_miniapp_account),
) -> dict:
    response.headers["Cache-Control"] = "private, no-store"
    return await reply_to_own_ticket(ticket_id, payload, account)
