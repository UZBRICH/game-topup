"""Operator-only editing of illustrative demo catalogue prices."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.database import SessionLocal
from app.models.entities import AdminLog, DemoCatalogPrice
from app.services.account_access import require_operator
from app.telegram.demo_catalog import GAMES
from app.web.games import GAMES_BY_SLUG

router = APIRouter(prefix="/api/admin/catalog", tags=["admin-catalog"])
Operator = dict


class DemoPriceUpdate(BaseModel):
    price_uzs: int = Field(gt=0, le=1_000_000_000_000)


@router.get("/packages")
async def list_demo_packages(_: Operator = Depends(require_operator)) -> dict:
    async with SessionLocal() as session:
        result = await session.execute(select(DemoCatalogPrice))
        overrides = {row.game_slug + ":" + row.package_id: row.price_uzs for row in result.scalars().all()}
    packages = []
    for slug, game in GAMES.items():
        display = GAMES_BY_SLUG.get(slug)
        for package_id, name, base_price in game["packages"]:
            key = slug + ":" + package_id
            packages.append({
                "game_slug": slug,
                "game_name": display.name if display else game["name"],
                "package_id": package_id,
                "package_name": name,
                "base_price_uzs": base_price,
                "price_uzs": overrides.get(key, base_price),
                "is_override": key in overrides,
            })
    return {"packages": packages, "demo": True}


@router.patch("/packages/{game_slug}/{package_id}")
async def update_demo_package_price(
    game_slug: str,
    package_id: str,
    payload: DemoPriceUpdate,
    operator: Operator = Depends(require_operator),
) -> dict:
    game = GAMES.get(game_slug)
    package = next((item for item in game["packages"] if item[0] == package_id), None) if game else None
    if package is None:
        raise HTTPException(status_code=404, detail="Demo package not found")
    async with SessionLocal() as session:
        result = await session.execute(select(DemoCatalogPrice).where(
            DemoCatalogPrice.game_slug == game_slug,
            DemoCatalogPrice.package_id == package_id,
        ))
        record = result.scalar_one_or_none()
        if record is None:
            record = DemoCatalogPrice(
                game_slug=game_slug,
                package_id=package_id,
                price_uzs=payload.price_uzs,
                updated_by_admin_user_id=operator["admin_user_id"],
                updated_at=datetime.now(timezone.utc),
            )
            session.add(record)
            await session.flush()
        else:
            record.price_uzs = payload.price_uzs
            record.updated_by_admin_user_id = operator["admin_user_id"]
            record.updated_at = datetime.now(timezone.utc)
        session.add(AdminLog(
            admin_user_id=operator["admin_user_id"],
            action="demo_catalog_price_updated",
            target_type="demo_catalog_price",
            target_id=record.id,
            details={"game_slug": game_slug, "package_id": package_id, "price_uzs": payload.price_uzs},
        ))
        await session.commit()
    return {"game_slug": game_slug, "package_id": package_id, "price_uzs": payload.price_uzs, "demo": True}
