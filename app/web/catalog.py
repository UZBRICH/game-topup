"""Read-only preview catalog backed by the same sample data as the Telegram bot.

All prices are illustrative and must not be treated as live supplier offers.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.telegram.demo_catalog import GAMES


@dataclass(frozen=True)
class Package:
    id: str
    name: str
    price_uzs: int


async def list_packages(game_slug: str) -> list[Package]:
    game = GAMES.get(game_slug)
    if game is None:
        return []
    return [
        Package(id=package_id, name=name, price_uzs=price)
        for package_id, name, price in game["packages"]
    ]
