"""Read-only preview catalog backed by the shared sample data.

Operator overrides are illustrative demo prices only. They never represent supplier offers.
"""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select

from app.config import get_settings
from app.database import SessionLocal
from app.models.entities import DemoCatalogPrice
from app.telegram.demo_catalog import GAMES


@dataclass(frozen=True)
class Package:
    id: str
    name: str
    price_uzs: int


def has_packages(game_slug: str) -> bool:
    game = GAMES.get(game_slug)
    return bool(game and game["packages"])


async def list_packages(game_slug: str) -> list[Package]:
    game = GAMES.get(game_slug)
    if game is None:
        return []
    packages = [
        Package(id=package_id, name=name, price_uzs=price)
        for package_id, name, price in game["packages"]
    ]
    # Unit tests deliberately use the immutable fixture catalog and do not require a DB.
    if get_settings().app_env == "test" or not packages:
        return packages
    async with SessionLocal() as session:
        result = await session.execute(
            select(DemoCatalogPrice).where(DemoCatalogPrice.game_slug == game_slug)
        )
        overrides = {row.package_id: row.price_uzs for row in result.scalars().all()}
    return [
        Package(pkg.id, pkg.name, overrides.get(pkg.id, pkg.price_uzs))
        for pkg in packages
    ]
