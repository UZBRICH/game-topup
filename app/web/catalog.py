"""Package catalog boundary.

No catalog endpoint exists in the backend yet, so nothing real can be listed. ``list_packages``
therefore returns an empty list and the UI shows an honest "not available" state. When the
backend contract is agreed, only this module (and ``static/js/api.js``) should change.
See docs/FRONTEND_INTEGRATION.md for the shape the storefront needs.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Package:
    id: str
    name: str
    price_uzs: int  # integer UZS, matching docs/DATABASE.md


async def list_packages(game_slug: str) -> list[Package]:
    return []
