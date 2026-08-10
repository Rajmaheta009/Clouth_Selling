from collections.abc import Generator

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import User, UserRole


def test_catalog_reads_and_admin_crud() -> None:
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        admin = User(name="Admin", email="admin@example.com", password_hash=hash_password("admin-password"), role=UserRole.ADMIN)
        db.add(admin)
        db.commit()
        db.refresh(admin)
        token = create_access_token(user_id=admin.id, role=admin.role.value)

    def override_get_db() -> Generator[Session, None, None]:
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    headers = {"Authorization": f"Bearer {token}"}
    try:
        with TestClient(app) as client:
            category = client.post(
                "/api/v1/categories",
                headers=headers,
                json={"name": "Kurtis", "slug": "kurtis"},
            )
            assert category.status_code == 201
            collection = client.post(
                "/api/v1/collections",
                headers=headers,
                json={"name": "New Arrivals", "slug": "new-arrivals"},
            )
            assert collection.status_code == 201
            product = client.post(
                "/api/v1/products",
                headers=headers,
                json={
                    "category_id": category.json()["id"],
                    "name": "Dawn Pleat Set",
                    "slug": "dawn-pleat-set",
                    "description": "A considered cotton silk set.",
                    "base_price": "2850.00",
                    "sku": "DB-001",
                    "collection_ids": [collection.json()["id"]],
                    "images": [{"image_url": "https://example.com/dawn.jpg", "is_primary": True}],
                    "variants": [{"sku": "DB-001-S-SAND", "size": "S", "color": "Sand", "price": "2850.00", "stock_quantity": 4}],
                },
            )
            assert product.status_code == 201
            assert product.json()["variants"][0]["sku"] == "DB-001-S-SAND"

            listing = client.get("/api/v1/products", params={"size": "S", "available_only": "true"})
            assert listing.status_code == 200
            assert listing.json()["total"] == 1
            assert listing.json()["items"][0]["name"] == "Dawn Pleat Set"

            unauthorized = client.post("/api/v1/categories", json={"name": "Dresses", "slug": "dresses"})
            assert unauthorized.status_code == 401
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()