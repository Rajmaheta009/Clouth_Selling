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


def test_cart_merges_on_login_and_cleans_guest_session() -> None:
    from app.core.security import create_access_token, hash_password
    from app.models.commerce import Cart
    from app.models.user import User, UserRole
    from sqlalchemy import select

    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        user = User(name="Test User", email="test@example.com", password_hash=hash_password("password123"), role=UserRole.CUSTOMER)
        product = Product(name="Dawn Set", slug="dawn-set", description="A set", base_price=Decimal("3000.00"), sku="DS-001")
        product.variants = [ProductVariant(sku="DS-001-S", size="S", color="Sand", price=Decimal("3000.00"), sale_price=Decimal("2500.00"), stock_quantity=10)]
        db.add_all([user, product])
        db.commit()
        db.refresh(user)
        db.refresh(product)
        user_id = user.id
        variant_id = product.variants[0].id
        token = create_access_token(user_id=user.id, role=user.role.value)

    def override_get_db() -> Generator[Session, None, None]:
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    guest_headers = {"X-Cart-Session": "guest-session-merge-test"}
    user_headers = {"Authorization": f"Bearer {token}", "X-Cart-Session": "guest-session-merge-test"}
    clean_guest_headers = {"X-Cart-Session": "guest-session-merge-test"}
    try:
        with TestClient(app) as client:
            # 1. Guest adds item
            res = client.post("/api/v1/cart/items", headers=guest_headers, json={"product_variant_id": variant_id, "quantity": 2})
            assert res.status_code == 200
            assert res.json()["item_count"] == 2

            # 2. User logs in and fetches cart with session header -> should merge guest cart into user cart
            merged_res = client.get("/api/v1/cart", headers=user_headers)
            assert merged_res.status_code == 200
            assert merged_res.json()["item_count"] == 2

            # 3. Verify guest cart row with that session_id was deleted/migrated
            with TestingSession() as db:
                guest_cart = db.scalar(select(Cart).where(Cart.session_id == "guest-session-merge-test", Cart.user_id.is_(None)))
                assert guest_cart is None
                user_cart = db.scalar(select(Cart).where(Cart.user_id == user_id))
                assert user_cart is not None
                assert len(user_cart.items) == 1

            # 4. Another unauthenticated user hitting that same session header gets a fresh empty cart
            empty_res = client.get("/api/v1/cart", headers=clean_guest_headers)
            assert empty_res.status_code == 200
            assert empty_res.json()["item_count"] == 0
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_user_cart_isolation() -> None:
    from app.core.security import create_access_token, hash_password
    from app.models.user import User, UserRole

    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        user_a = User(name="User A", email="a@example.com", password_hash=hash_password("password123"), role=UserRole.CUSTOMER)
        user_b = User(name="User B", email="b@example.com", password_hash=hash_password("password123"), role=UserRole.CUSTOMER)
        product = Product(name="Item", slug="item", description="A set", base_price=Decimal("1000.00"), sku="IT-001")
        product.variants = [
            ProductVariant(sku="IT-001-A", size="S", color="Red", price=Decimal("1000.00"), stock_quantity=10),
            ProductVariant(sku="IT-001-B", size="M", color="Blue", price=Decimal("1200.00"), stock_quantity=10),
        ]
        db.add_all([user_a, user_b, product])
        db.commit()
        db.refresh(user_a)
        db.refresh(user_b)
        db.refresh(product)
        var_a_id = product.variants[0].id
        var_b_id = product.variants[1].id
        token_a = create_access_token(user_id=user_a.id, role=user_a.role.value)
        token_b = create_access_token(user_id=user_b.id, role=user_b.role.value)

    def override_get_db() -> Generator[Session, None, None]:
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            # User A adds item A
            res_a = client.post("/api/v1/cart/items", headers={"Authorization": f"Bearer {token_a}"}, json={"product_variant_id": var_a_id, "quantity": 1})
            assert res_a.status_code == 200
            assert res_a.json()["item_count"] == 1
            assert res_a.json()["items"][0]["product_variant"]["sku"] == "IT-001-A"

            # User B checks cart -> should be empty
            res_b_empty = client.get("/api/v1/cart", headers={"Authorization": f"Bearer {token_b}"})
            assert res_b_empty.status_code == 200
            assert res_b_empty.json()["item_count"] == 0

            # User B adds item B
            res_b = client.post("/api/v1/cart/items", headers={"Authorization": f"Bearer {token_b}"}, json={"product_variant_id": var_b_id, "quantity": 3})
            assert res_b.status_code == 200
            assert res_b.json()["item_count"] == 3
            assert res_b.json()["items"][0]["product_variant"]["sku"] == "IT-001-B"

            # User A checks cart -> still only item A
            res_a_check = client.get("/api/v1/cart", headers={"Authorization": f"Bearer {token_a}"})
            assert res_a_check.status_code == 200
            assert res_a_check.json()["item_count"] == 1
            assert res_a_check.json()["items"][0]["product_variant"]["sku"] == "IT-001-A"
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()

