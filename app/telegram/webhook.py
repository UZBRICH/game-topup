"""Telegram webhook endpoint for the preview bot."""

from __future__ import annotations

import hmac
import json
from typing import Any

from aiogram.types import Update
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

router = APIRouter()


@router.post("/telegram/webhook", include_in_schema=False)
async def telegram_webhook(request: Request) -> JSONResponse:
    """Accept Telegram updates only when the configured webhook secret matches."""
    bot = getattr(request.app.state, "telegram_bot", None)
    dispatcher = getattr(request.app.state, "telegram_dispatcher", None)
    secret = getattr(request.app.state, "telegram_webhook_secret", None)
    if bot is None or dispatcher is None or not secret:
        return JSONResponse({"detail": "Telegram webhook is not configured"}, status_code=503)

    supplied_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not hmac.compare_digest(supplied_secret.encode("utf-8"), secret.encode("utf-8")):
        return JSONResponse({"detail": "Invalid webhook secret"}, status_code=403)

    try:
        payload: Any = await request.json()
        update = Update.model_validate(payload)
    except (json.JSONDecodeError, ValidationError, ValueError):
        return JSONResponse({"detail": "Invalid Telegram update"}, status_code=400)

    await dispatcher.feed_update(bot, update)
    return JSONResponse({"ok": True})
