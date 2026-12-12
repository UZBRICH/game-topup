"""Atomic shared rate limits for demo order creation."""

from __future__ import annotations

import hashlib

from fastapi import HTTPException
from redis.asyncio import Redis

from app.config import get_settings


_INCREMENT_WITH_TTL = '''
local count = redis.call('INCR', KEYS[1])
if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end
return count
'''


async def enforce_demo_order_rate_limit(identity: str, *, limit: int, window_seconds: int) -> None:
    """Enforce a per-identity limit atomically across all app instances."""
    digest = hashlib.sha256(identity.encode('utf-8')).hexdigest()
    key = f'game-topup:demo-order-rate:{digest}'
    redis = Redis.from_url(get_settings().redis_url, decode_responses=True)
    try:
        count = int(await redis.eval(_INCREMENT_WITH_TTL, 1, key, window_seconds))
    except Exception:
        raise HTTPException(status_code=503, detail='Order protection is temporarily unavailable. Please try again shortly.') from None
    finally:
        try:
            await redis.aclose()
        except Exception:
            pass
    if count > limit:
        raise HTTPException(status_code=429, detail='Too many demo orders. Please wait before trying again.')
