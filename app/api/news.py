"""Public gaming news and operator-managed publishing tools."""
from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone
from typing import Literal

from aiogram import Bot
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, or_, select

from app.config import get_settings
from app.database import SessionLocal
from app.models.entities import AdminLog, NewsArticle
from app.services.account_access import require_operator
from app.web.games import GAMES_BY_SLUG

router = APIRouter(tags=["news"])
Operator = dict
LANGUAGES = ("uz", "ru", "en")


class NewsPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    slug: str = Field(min_length=3, max_length=180, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    category: Literal["game_update", "new_release", "esports", "promotion", "platform"]
    game_slug: str | None = Field(default=None, max_length=80)
    cover_image_url: str | None = Field(default=None, max_length=1000)
    featured: bool = False
    status: Literal["draft", "published"] = "draft"
    publish_at: datetime | None = None
    title_uz: str = Field(min_length=3, max_length=180)
    title_ru: str = Field(min_length=3, max_length=180)
    title_en: str = Field(min_length=3, max_length=180)
    excerpt_uz: str = Field(min_length=10, max_length=400)
    excerpt_ru: str = Field(min_length=10, max_length=400)
    excerpt_en: str = Field(min_length=10, max_length=400)
    body_uz: str = Field(min_length=20, max_length=20000)
    body_ru: str = Field(min_length=20, max_length=20000)
    body_en: str = Field(min_length=20, max_length=20000)


def _article(row: NewsArticle, lang: str) -> dict:
    lang = lang if lang in LANGUAGES else "uz"
    return {
        "id": str(row.id), "slug": row.slug, "category": row.category,
        "game_slug": row.game_slug, "cover_image_url": row.cover_image_url,
        "featured": row.featured, "status": row.status,
        "title": getattr(row, f"title_{lang}"),
        "excerpt": getattr(row, f"excerpt_{lang}"),
        "body": getattr(row, f"body_{lang}"),
        "published_at": row.published_at.isoformat() if row.published_at else None,
        "publish_at": row.publish_at.isoformat() if row.publish_at else None,
        "created_at": row.created_at.isoformat(),
        "updated_at": row.updated_at.isoformat(),
    }


async def _published(session, *, category: str | None = None, game: str | None = None,
                     q: str | None = None, limit: int = 12, offset: int = 0):
    now = datetime.now(timezone.utc)
    filters = [NewsArticle.status == "published",
               or_(NewsArticle.publish_at.is_(None), NewsArticle.publish_at <= now)]
    if category in {"game_update", "new_release", "esports", "promotion", "platform"}:
        filters.append(NewsArticle.category == category)
    if game:
        filters.append(NewsArticle.game_slug == game)
    if q and q.strip():
        term = f"%{q.strip()[:80]}%"
        filters.append(or_(NewsArticle.title_uz.ilike(term), NewsArticle.title_ru.ilike(term),
                           NewsArticle.title_en.ilike(term), NewsArticle.excerpt_uz.ilike(term),
                           NewsArticle.excerpt_ru.ilike(term), NewsArticle.excerpt_en.ilike(term)))
    return await session.execute(
        select(NewsArticle).where(*filters)
        .order_by(desc(NewsArticle.featured), desc(NewsArticle.published_at), desc(NewsArticle.created_at))
        .offset(offset).limit(limit)
    )


@router.get("/api/news")
async def list_news(
    lang: Literal["uz", "ru", "en"] = "uz",
    category: str | None = None,
    game: str | None = Query(default=None, max_length=80),
    q: str | None = Query(default=None, max_length=80),
    limit: int = Query(default=12, ge=1, le=30),
    offset: int = Query(default=0, ge=0),
) -> dict:
    async with SessionLocal() as session:
        result = await _published(session, category=category, game=game, q=q, limit=limit, offset=offset)
        rows = result.scalars().all()
        return {"articles": [_article(row, lang) for row in rows], "limit": limit,
                "offset": offset, "has_more": len(rows) == limit}


@router.get("/api/news/{slug}")
async def get_news(slug: str, lang: Literal["uz", "ru", "en"] = "uz") -> dict:
    now = datetime.now(timezone.utc)
    async with SessionLocal() as session:
        result = await session.execute(select(NewsArticle).where(
            NewsArticle.slug == slug, NewsArticle.status == "published",
            or_(NewsArticle.publish_at.is_(None), NewsArticle.publish_at <= now),
        ))
        row = result.scalar_one_or_none()
        if row is None:
            raise HTTPException(status_code=404, detail="News article not found")
        return {"article": _article(row, lang)}


@router.get("/api/admin/news")
async def admin_news(_: Operator = Depends(require_operator)) -> dict:
    async with SessionLocal() as session:
        result = await session.execute(select(NewsArticle).order_by(desc(NewsArticle.updated_at)).limit(200))
        articles = []
        for row in result.scalars().all():
            item = _article(row, "uz")
            for lang in LANGUAGES:
                for field in ("title", "excerpt", "body"):
                    item[f"{field}_{lang}"] = getattr(row, f"{field}_{lang}")
            articles.append(item)
        return {"articles": articles}


@router.post("/api/admin/news", status_code=201)
async def create_news(payload: NewsPayload, operator: Operator = Depends(require_operator)) -> dict:
    if payload.game_slug and payload.game_slug not in GAMES_BY_SLUG:
        raise HTTPException(status_code=422, detail="Unknown related game")
    if payload.cover_image_url and not payload.cover_image_url.startswith(("https://", "/static/")):
        raise HTTPException(status_code=422, detail="Cover image must use HTTPS or a local static path")
    now = datetime.now(timezone.utc)
    row = NewsArticle(id=uuid.uuid4(), **payload.model_dump(),
                      published_at=now if payload.status == "published" else None)
    async with SessionLocal() as session:
        existing = await session.execute(select(NewsArticle.id).where(NewsArticle.slug == row.slug))
        if existing.scalar_one_or_none() is not None:
            raise HTTPException(status_code=409, detail="An article with this URL already exists")
        session.add(row)
        await session.flush()
        session.add(AdminLog(admin_user_id=operator["admin_user_id"],
            action="news_article_created", target_type="news_article", target_id=row.id,
            details={"slug": row.slug, "status": row.status}))
        await session.commit()
        return {"article": _article(row, "uz")}


@router.patch("/api/admin/news/{article_id}")
async def update_news(article_id: uuid.UUID, payload: NewsPayload,
                      operator: Operator = Depends(require_operator)) -> dict:
    if payload.game_slug and payload.game_slug not in GAMES_BY_SLUG:
        raise HTTPException(status_code=422, detail="Unknown related game")
    if payload.cover_image_url and not payload.cover_image_url.startswith(("https://", "/static/")):
        raise HTTPException(status_code=422, detail="Cover image must use HTTPS or a local static path")
    async with SessionLocal() as session:
        row = await session.get(NewsArticle, article_id)
        if row is None:
            raise HTTPException(status_code=404, detail="News article not found")
        existing = await session.execute(select(NewsArticle.id).where(
            NewsArticle.slug == payload.slug, NewsArticle.id != row.id))
        if existing.scalar_one_or_none() is not None:
            raise HTTPException(status_code=409, detail="An article with this URL already exists")
        previous = row.status
        for key, value in payload.model_dump().items():
            setattr(row, key, value)
        if row.status == "published" and row.published_at is None:
            row.published_at = datetime.now(timezone.utc)
        if row.status == "draft":
            row.published_at = None
        session.add(AdminLog(admin_user_id=operator["admin_user_id"],
            action="news_article_updated", target_type="news_article", target_id=row.id,
            details={"slug": row.slug, "from": previous, "to": row.status}))
        await session.commit()
        return {"article": _article(row, "uz")}


@router.delete("/api/admin/news/{article_id}", status_code=204)
async def delete_news(article_id: uuid.UUID, operator: Operator = Depends(require_operator)) -> None:
    async with SessionLocal() as session:
        row = await session.get(NewsArticle, article_id)
        if row is None:
            raise HTTPException(status_code=404, detail="News article not found")
        session.add(AdminLog(admin_user_id=operator["admin_user_id"],
            action="news_article_deleted", target_type="news_article", target_id=row.id,
            details={"slug": row.slug}))
        await session.delete(row)
        await session.commit()


@router.post("/api/admin/news/{article_id}/announce")
async def announce_news(article_id: uuid.UUID, request: Request,
                        operator: Operator = Depends(require_operator)) -> dict:
    """Manually publish an article link to the configured Telegram announcement channel."""
    settings = get_settings()
    channel_id = os.getenv("NEWS_TELEGRAM_CHANNEL_ID", "").strip()
    token = settings.bot_token.get_secret_value().strip() if settings.bot_token else ""
    if not channel_id or not token:
        raise HTTPException(status_code=409, detail="Telegram news channel is not configured")
    async with SessionLocal() as session:
        row = await session.get(NewsArticle, article_id)
        now = datetime.now(timezone.utc)
        if row is None or row.status != "published" or (row.publish_at and row.publish_at > now):
            raise HTTPException(status_code=409, detail="Publish the article before announcing it")
        url = str(request.base_url).rstrip("/") + "/uz/news/" + row.slug
        message = f"🎮 {row.title_uz}\n\n{row.excerpt_uz}\n\n{url}"
        bot = Bot(token=token)
        try:
            await bot.send_message(chat_id=channel_id, text=message, disable_web_page_preview=False)
        finally:
            await bot.session.close()
        session.add(AdminLog(admin_user_id=operator["admin_user_id"],
            action="news_article_announced", target_type="news_article", target_id=row.id,
            details={"channel_configured": True}))
        await session.commit()
    return {"announced": True}
