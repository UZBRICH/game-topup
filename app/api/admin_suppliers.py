"""Operator-only supplier and product-mapping readiness inventory.

This is visibility for configuration review only. It does not connect to suppliers,
activate credentials, or submit fulfilment requests.
"""
from __future__ import annotations

from sqlalchemy import select
from fastapi import APIRouter, Depends

from app.database import SessionLocal
from app.models.entities import Game, Product, Supplier, SupplierProduct
from app.services.account_access import require_operator

router = APIRouter(prefix="/api/admin/suppliers", tags=["admin-suppliers"])
Operator = dict


async def build_supplier_readiness(session) -> dict:
    suppliers_result = await session.execute(
        select(Supplier).order_by(Supplier.name, Supplier.code)
    )
    suppliers = suppliers_result.scalars().all()

    mappings_result = await session.execute(
        select(SupplierProduct, Product, Game)
        .join(Product, Product.id == SupplierProduct.product_id)
        .join(Game, Game.id == Product.game_id)
        .order_by(SupplierProduct.supplier_id, Game.slug, Product.name, SupplierProduct.supplier_sku)
    )
    supplier_active = {str(supplier.id): bool(supplier.is_active) for supplier in suppliers}
    mappings_by_supplier: dict[str, list[dict]] = {}
    for mapping, product, game in mappings_result.all():
        supplier_id = str(mapping.supplier_id)
        mappings_by_supplier.setdefault(supplier_id, []).append({
            "id": str(mapping.id),
            "product_id": str(product.id),
            "product_name": product.name,
            "game_slug": game.slug,
            "supplier_sku": mapping.supplier_sku,
            "cost_uzs": int(mapping.cost_uzs),
            "is_active": bool(mapping.is_active),
            "product_is_active": bool(product.is_active),
            "game_is_active": bool(game.is_active),
            # This means eligible for the internal queue only, not supplier delivery.
            "queue_eligible": bool(
                mapping.is_active
                and supplier_active.get(supplier_id, False)
                and product.is_active
                and game.is_active
            ),
        })

    items = []
    for supplier in suppliers:
        mappings = mappings_by_supplier.get(str(supplier.id), [])
        active_mappings = sum(1 for mapping in mappings if mapping["is_active"])
        items.append({
            "id": str(supplier.id),
            "name": supplier.name,
            "code": supplier.code,
            "is_active": bool(supplier.is_active),
            "mapping_count": len(mappings),
            "active_mapping_count": active_mappings,
            "mappings": mappings,
        })

    return {
        "suppliers": items,
        "supplier_count": len(items),
        "active_supplier_count": sum(1 for item in items if item["is_active"]),
        "note": "Configuration visibility only. No supplier API calls or game top-ups are performed.",
        "demo": True,
    }


@router.get("/readiness")
async def list_supplier_readiness(_: Operator = Depends(require_operator)) -> dict:
    async with SessionLocal() as session:
        return await build_supplier_readiness(session)
