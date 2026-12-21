import uuid

import pytest
from sqlalchemy import select

from app.models.entities import Game, Product, Supplier, SupplierProduct
from app.api.admin_suppliers import build_supplier_readiness


@pytest.mark.asyncio
async def test_supplier_readiness_reports_mappings_without_claiming_delivery(
    isolated_session_factory,
):
    async with isolated_session_factory() as session:
        async with session.begin():
            game = Game(slug=f"readiness-{uuid.uuid4()}", is_active=True)
            supplier = Supplier(
                name="Readiness test supplier",
                code=f"readiness-{uuid.uuid4()}",
                is_active=False,
            )
            session.add_all([game, supplier])
            await session.flush()
            product = Product(
                game_id=game.id,
                sku=f"readiness-product-{uuid.uuid4()}",
                name="Readiness test package",
                price_uzs=12_000,
                is_active=True,
            )
            session.add(product)
            await session.flush()
            mapping = SupplierProduct(
                supplier_id=supplier.id,
                product_id=product.id,
                supplier_sku="READINESS-SKU",
                cost_uzs=9_000,
                is_active=True,
            )
            session.add(mapping)
            await session.flush()

            result = await build_supplier_readiness(session)

            item = next(row for row in result["suppliers"] if row["id"] == str(supplier.id))
            assert item["is_active"] is False
            assert item["mapping_count"] == 1
            assert item["active_mapping_count"] == 1
            assert item["mappings"][0]["supplier_sku"] == "READINESS-SKU"
            assert item["mappings"][0]["queue_eligible"] is True
            assert "No supplier API calls" in result["note"]
            assert result["demo"] is True


def test_supplier_readiness_endpoint_rejects_anonymous_visitors():
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as client:
        response = client.get("/api/admin/suppliers/readiness")
    assert response.status_code == 401
