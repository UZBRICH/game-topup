"""Preview-only order creation from the Telegram Mini App."""
from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.demo_orders import DemoOrderRequest, create_demo_order
from app.api.telegram_account import require_miniapp_account

router = APIRouter(prefix="/api/miniapp/demo", tags=["miniapp-demo-orders"])


@router.post("/orders", status_code=201)
async def create_miniapp_demo_order(
    payload: DemoOrderRequest,
    response: Response,
    account: dict = Depends(require_miniapp_account),
) -> dict:
    """Save a demo order for the verified Telegram user; never charge or fulfil it."""
    response.headers["Cache-Control"] = "private, no-store"
    if payload.payment_method != "demo":
        raise HTTPException(
            status_code=422,
            detail="The Mini App only supports demo orders; payments are not enabled.",
            headers={"Cache-Control": "private, no-store"},
        )
    return await create_demo_order(payload, account)
