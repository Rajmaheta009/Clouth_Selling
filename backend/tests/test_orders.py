from collections.abc import Generator
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.catalog import Product, ProductVariant
from app.models.marketing import Coupon, DiscountType
from app.models.user import User, UserRole


def test_checkout_uses_database_price_and_idempotency() -> None:
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        user = User(name="Customer", email="customer@example.com", password_hash=hash_password("customer-password"), role=UserRole.CUSTOMER)
        product = Product(name="Verified Set", slug="verified-set", description="A set", base_price=Decimal("3000.00"), sku="VS-001")
        product.variants = [ProductVariant(sku="VS-001-M", size="M", color="Black", price=Decimal("3000.00"), stock_quantity=3)]
        db.add_all([user, product])
        db.commit()
        db.refresh(user)
        db.refresh(product)
        variant_id = product.variants[0].id
        from app.models.commerce import Cart, CartItem
        cart = Cart(user_id=user.id)
        cart.items = [CartItem(product_variant_id=variant_id, quantity=1, price=Decimal("1.00"))]
        db.add(cart)
        db.commit()
        token = create_access_token(user_id=user.id, role=user.role.value)

    def override_get_db() -> Generator[Session, None, None]:
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"shipping_address": {"full_name": "Customer", "phone": "9876543210", "address_line1": "1 Main Road", "city": "Pune", "state": "Maharashtra", "postal_code": "411001"}, "payment_method": "cod", "idempotency_key": "FB-ORDER-UNIQUE-1234"}
    try:
        with TestClient(app) as client:
            response = client.post("/api/v1/orders", headers=headers, json=payload)
            assert response.status_code == 201
            assert response.json()["subtotal"] == "3000.00"
            assert response.json()["total_amount"] == "3150.00"
            assert response.json()["shipping_address"]["city"] == "Pune"
            assert response.json()["created_at"] is not None
            repeated = client.post("/api/v1/orders", headers=headers, json=payload)
            assert repeated.status_code == 201
            assert repeated.json()["id"] == response.json()["id"]
            admin_denied = client.get("/api/v1/admin/dashboard", headers=headers)
            assert admin_denied.status_code == 403

        with TestingSession() as db:
            var = db.get(ProductVariant, variant_id)
            assert var.stock_quantity == 2
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_coupon_validation_enforces_minimum_and_discount() -> None:
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        db.add(Coupon(code="WELCOME10", discount_type=DiscountType.PERCENTAGE, discount_value=Decimal("10.00"), minimum_order_amount=Decimal("1000.00"), maximum_discount=Decimal("200.00")))
        db.commit()

    def override_get_db() -> Generator[Session, None, None]:
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            valid = client.post("/api/v1/coupons/validate", json={"code": "welcome10", "subtotal": "1500.00"})
            assert valid.status_code == 200
            assert valid.json()["discount"] == "150.00"
            invalid = client.post("/api/v1/coupons/validate", json={"code": "WELCOME10", "subtotal": "500.00"})
            assert invalid.json()["valid"] is False
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
