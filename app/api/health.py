from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
router=APIRouter(tags=['health'])
@router.get('/health')
async def health():
    return {'status':'ok'}
@router.get('/health/ready')
async def ready(session: AsyncSession=Depends(get_db)):
    await session.execute(text('SELECT 1'))
    return {'status':'ready','database':'ok'}
