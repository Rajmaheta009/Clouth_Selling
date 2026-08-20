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
from app.models.catalog import Category, Product, ProductVariant
from app.models.engagement import Review
from app.models.marketing import ContactMessage, ContactStatus, Coupon, DiscountType
from app.models.user import User, UserRole


def test_admin_product_review_coupon_and_contact_management() -> None:
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)

    with TestingSession() as db:
        admin = User(name="Admin User", email="admin@test.com", password_hash=hash_password("adminpass"), role=UserRole.ADMIN)
        cat = Category(name="Test Category", slug="test-category")
        db.add_all([admin, cat])
        db.commit()
        db.refresh(admin)
        db.refresh(cat)
        admin_token = create_access_token(user_id=admin.id, role=admin.role.value)
        cat_id = cat.id

    def override_get_db() -> Generator[Session, None, None]:
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    headers = {"Authorization": f"Bearer {admin_token}"}

    try:
        with TestClient(app) as client:
            # 1. Test Create Product
            prod_payload = {
                "name": "Silk Tunic",
                "slug": "silk-tunic",
                "category_id": cat_id,
                "description": "Luxurious pure silk tunic.",
                "brand": "Friend's Brand",
                "base_price": "2999.00",
                "sale_price": "2499.00",
                "sku": "ST-001",
                "gender": "women",
                "is_featured": True,
                "is_active": True,
                "images": [{"image_url": "https://example.com/tunic.jpg", "alt_text": "Silk Tunic", "is_primary": True, "sort_order": 0}],
                "variants": [
                    {"sku": "ST-001-S", "size": "S", "color": "Navy", "price": "2999.00", "sale_price": "2499.00", "stock_quantity": 10},
                    {"sku": "ST-001-M", "size": "M", "color": "Navy", "price": "2999.00", "sale_price": "2499.00", "stock_quantity": 15},
                ],
            }
            create_res = client.post("/api/v1/admin/products", headers=headers, json=prod_payload)
            assert create_res.status_code == 201
            created_prod = create_res.json()
            assert created_prod["name"] == "Silk Tunic"
            assert len(created_prod["variants"]) == 2
            product_id = created_prod["id"]

            # 2. Test Update Product
            update_res = client.put(f"/api/v1/admin/products/{product_id}", headers=headers, json={"name": "Silk Tunic Edition II", "base_price": "3199.00"})
            assert update_res.status_code == 200
            assert update_res.json()["name"] == "Silk Tunic Edition II"

            # 3. Test Create & Manage Coupon
            coupon_res = client.post(
                "/api/v1/admin/coupons",
                headers=headers,
                json={
                    "code": "SUMMER25",
                    "discount_type": "percentage",
                    "discount_value": "25.00",
                    "minimum_order_amount": "2000.00",
                    "maximum_discount": "1000.00",
                    "is_active": True,
                },
            )
            assert coupon_res.status_code == 201
            coupon_id = coupon_res.json()["id"]

            coupons_list = client.get("/api/v1/admin/coupons", headers=headers)
            assert coupons_list.status_code == 200
            assert len(coupons_list.json()) >= 1

            toggle_coupon = client.put(f"/api/v1/admin/coupons/{coupon_id}", headers=headers, json={"is_active": False})
            assert toggle_coupon.status_code == 200
            assert toggle_coupon.json()["is_active"] is False

            # 4. Test Customer Contact Reply
            with TestingSession() as db:
                msg = ContactMessage(name="Buyer", email="buyer@test.com", subject="Question", message="Hello help me", status=ContactStatus.NEW)
                db.add(msg)
                db.commit()
                db.refresh(msg)
                msg_id = msg.id

            reply_res = client.put(
                f"/api/v1/admin/contacts/{msg_id}/reply",
                headers=headers,
                json={"reply": "Here is your solution, thank you for reaching out.", "status": "resolved"},
            )
            assert reply_res.status_code == 200
            assert reply_res.json()["status"] == "resolved"
            assert reply_res.json()["admin_reply"] == "Here is your solution, thank you for reaching out."

            # 5. Test Review Moderation
            with TestingSession() as db:
                rev = Review(user_id=admin.id, product_id=product_id, rating=5, comment="Great fit!", is_approved=False)
                db.add(rev)
                db.commit()
                db.refresh(rev)
                rev_id = rev.id

            reviews_res = client.get("/api/v1/admin/reviews", headers=headers)
            assert reviews_res.status_code == 200
            assert len(reviews_res.json()) >= 1

            approve_res = client.put(f"/api/v1/admin/reviews/{rev_id}/status", headers=headers, json={"is_approved": True})
            assert approve_res.status_code == 200
            assert approve_res.json()["is_approved"] is True

            # 6. Test Delete Product
            del_res = client.delete(f"/api/v1/admin/products/{product_id}", headers=headers)
            assert del_res.status_code == 204
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
