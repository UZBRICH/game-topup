import asyncio

import pytest
from fastapi import HTTPException

from app.services import demo_order_rate_limit


class FakeRedis:
    def __init__(self, fail=False):
        self.counts = {}
        self.closed = False
        self.fail = fail

    async def eval(self, script, key_count, key, ttl):
        assert key_count == 1
        assert 'INCR' in script and 'EXPIRE' in script
        assert ttl == 900
        if self.fail:
            raise ConnectionError('redis unavailable')
        self.counts[key] = self.counts.get(key, 0) + 1
        return self.counts[key]

    async def aclose(self):
        self.closed = True


def setup_fake_redis(monkeypatch, redis):
    monkeypatch.setattr(demo_order_rate_limit.Redis, 'from_url', lambda *args, **kwargs: redis)
    settings = type('Settings', (), {'redis_url': 'redis://localhost/0'})()
    monkeypatch.setattr(demo_order_rate_limit, 'get_settings', lambda: settings)


def test_demo_order_rate_limit_is_atomic_and_enforces_limit(monkeypatch):
    redis = FakeRedis()
    setup_fake_redis(monkeypatch, redis)

    async def run():
        for _ in range(3):
            await demo_order_rate_limit.enforce_demo_order_rate_limit('phone:+998901234567', limit=3, window_seconds=900)
        with pytest.raises(HTTPException) as error:
            await demo_order_rate_limit.enforce_demo_order_rate_limit('phone:+998901234567', limit=3, window_seconds=900)
        assert error.value.status_code == 429

    asyncio.run(run())
    assert redis.closed is True


def test_demo_order_rate_limit_fails_closed_when_redis_is_unavailable(monkeypatch):
    redis = FakeRedis(fail=True)
    setup_fake_redis(monkeypatch, redis)
    with pytest.raises(HTTPException) as error:
        asyncio.run(demo_order_rate_limit.enforce_demo_order_rate_limit('user:123', limit=5, window_seconds=900))
    assert error.value.status_code == 503
    assert redis.closed is True
