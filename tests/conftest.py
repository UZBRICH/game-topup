import os

import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

# Set required local test settings before application modules are imported.
os.environ.setdefault('APP_ENV','test')
os.environ.setdefault('APP_SECRET_KEY','test-only-secret-key-not-for-production')
os.environ.setdefault('DATABASE_URL','postgresql+asyncpg://test:test@localhost/test_db')
os.environ.setdefault('REDIS_URL','redis://localhost:6379/15')



@pytest_asyncio.fixture
async def isolated_session_factory():
    """Use a per-test async engine to avoid sharing pooled connections across loops."""
    from app.config import get_settings

    engine = create_async_engine(get_settings().database_url, poolclass=NullPool)
    try:
        yield async_sessionmaker(engine, expire_on_commit=False)
    finally:
        await engine.dispose()
