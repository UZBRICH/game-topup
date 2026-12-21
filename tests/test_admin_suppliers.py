import uuid

import pytest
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
            assert item["mappings"][0]["product_is_active"] is True
            assert item["mappings"][0]["game_is_active"] is True
            assert item["mappings"][0]["queue_eligible"] is False

            supplier.is_active = True
            await session.flush()
            active_result = await build_supplier_readiness(session)
            active_item = next(row for row in active_result["suppliers"] if row["id"] == str(supplier.id))
            assert active_item["mappings"][0]["queue_eligible"] is True

            product.is_active = False
            await session.flush()
            inactive_product_result = await build_supplier_readiness(session)
            inactive_product_item = next(
                row for row in inactive_product_result["suppliers"] if row["id"] == str(supplier.id)
            )
            assert inactive_product_item["mappings"][0]["queue_eligible"] is False
            assert "No supplier API calls" in result["note"]
            assert result["demo"] is True


def test_supplier_readiness_endpoint_rejects_anonymous_visitors():
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as client:
        response = client.get("/api/admin/suppliers/readiness")
    assert response.status_code == 401


def test_supplier_readiness_operator_page_is_localized_and_uses_safe_rendering():
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as client:
        for language in ("uz", "ru", "en"):
            response = client.get(f"/{language}/admin/suppliers")
            assert response.status_code == 200
            assert 'data-admin-suppliers' in response.text
            assert 'data-suppliers-refresh' in response.text
        script = client.get("/static/js/admin-suppliers.js").text

    assert "textContent" in script
    assert "innerHTML" not in script
    assert "/api/admin/suppliers/readiness" in script
