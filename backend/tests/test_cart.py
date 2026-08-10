from collections.abc import Generator
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.catalog import Product, ProductVariant


def test_guest_cart_uses_database_price_and_merges_variants() -> None:
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        product = Product(name="Dawn Set", slug="dawn-set", description="A set", base_price=Decimal("3000.00"), sku="DS-001")
        product.variants = [ProductVariant(sku="DS-001-S", size="S", color="Sand", price=Decimal("3000.00"), sale_price=Decimal("2500.00"), stock_quantity=5)]
        db.add(product)
        db.commit()
        db.refresh(product)
        variant_id = product.variants[0].id

    def override_get_db() -> Generator[Session, None, None]:
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    headers = {"X-Cart-Session": "guest-session-1"}
    try:
        with TestClient(app) as client:
            first = client.post("/api/v1/cart/items", headers=headers, json={"product_variant_id": variant_id, "quantity": 2, "price": "1.00"})
            assert first.status_code == 200
            assert first.json()["items"][0]["price"] == "2500.00"
            assert first.json()["subtotal"] == "5000.00"

            merged = client.post("/api/v1/cart/items", headers=headers, json={"product_variant_id": variant_id, "quantity": 1})
            assert merged.status_code == 200
            assert merged.json()["items"][0]["quantity"] == 3

            too_many = client.put(f"/api/v1/cart/items/{merged.json()['items'][0]['id']}", headers=headers, json={"quantity": 6})
            assert too_many.status_code == 400
            assert too_many.json()["detail"] == "Requested quantity is not available"

            cleared = client.delete("/api/v1/cart", headers=headers)
            assert cleared.status_code == 204
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
