"""Database Seeder for Friend's Brand E-Commerce.

Populates categories, collections, products with variants, images, active coupons,
and default admin and customer user accounts.

Run via:
    python -m app.db.seed
"""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.catalog import Category, Collection, Product, ProductImage, ProductVariant
from app.models.engagement import Review, Wishlist
from app.models.marketing import ContactMessage, ContactStatus, Coupon, DiscountType, Testimonial
from app.models.user import Address, User, UserRole


def seed_database() -> None:
    print("[INFO] Initializing schema...")
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        print("[INFO] Seeding Users...")
        admin = db.scalar(select(User).where(User.email == "admin@friendsbrand.com"))
        if not admin:
            admin = User(
                name="Savan Admin",
                email="admin@friendsbrand.com",
                phone="+91 98765 43210",
                password_hash=hash_password("admin123456"),
                role=UserRole.ADMIN,
                is_active=True,
            )
            db.add(admin)

        customer = db.scalar(select(User).where(User.email == "customer@example.com"))
        if not customer:
            customer = User(
                name="Asha Rao",
                email="customer@example.com",
                phone="+91 98234 56789",
                password_hash=hash_password("customer123456"),
                role=UserRole.CUSTOMER,
                is_active=True,
            )
            db.add(customer)
            db.flush()
            db.add(
                Address(
                    user_id=customer.id,
                    full_name="Asha Rao",
                    phone="+91 98234 56789",
                    address_line1="402, Lotus Enclave, 12th Main",
                    address_line2="Indiranagar",
                    city="Bengaluru",
                    state="Karnataka",
                    postal_code="560038",
                    country="India",
                    is_default=True,
                )
            )

        print("[INFO] Seeding Categories...")
        cat_kurtas = db.scalar(select(Category).where(Category.slug == "kurtas-sets"))
        if not cat_kurtas:
            cat_kurtas = Category(
                name="Kurtas & Sets",
                slug="kurtas-sets",
                description="Considered silhouettes crafted in pure cotton, mulmul, and silk blends.",
                image_url="https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=800&q=85",
            )
            db.add(cat_kurtas)

        cat_tailoring = db.scalar(select(Category).where(Category.slug == "soft-tailoring"))
        if not cat_tailoring:
            cat_tailoring = Category(
                name="Soft Tailoring",
                slug="soft-tailoring",
                description="Relaxed jackets, structured tunics, and linen layers for all-day ease.",
                image_url="https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=800&q=85",
            )
            db.add(cat_tailoring)

        cat_occasion = db.scalar(select(Category).where(Category.slug == "occasion-wear"))
        if not cat_occasion:
            cat_occasion = Category(
                name="Occasion Wear",
                slug="occasion-wear",
                description="Hand-embroidered festive coordinates with subtle luster and grace.",
                image_url="https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=800&q=85",
            )
            db.add(cat_occasion)

        cat_essentials = db.scalar(select(Category).where(Category.slug == "everyday-essentials"))
        if not cat_essentials:
            cat_essentials = Category(
                name="Everyday Essentials",
                slug="everyday-essentials",
                description="Comfortable co-ord sets, palazzos, and everyday tops.",
                image_url="https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=800&q=85",
            )
            db.add(cat_essentials)

        db.flush()

        print("[INFO] Seeding Collections...")
        col_new = db.scalar(select(Collection).where(Collection.slug == "new-arrivals"))
        if not col_new:
            col_new = Collection(
                name="New Arrivals",
                slug="new-arrivals",
                description="The freshest expressions of Indian modern craftsmanship.",
            )
            db.add(col_new)

        col_everyday = db.scalar(select(Collection).where(Collection.slug == "everyday-edit"))
        if not col_everyday:
            col_everyday = Collection(
                name="The Everyday Edit",
                slug="everyday-edit",
                description="Staple layers designed to be worn on repeat.",
            )
            db.add(col_everyday)

        col_quiet = db.scalar(select(Collection).where(Collection.slug == "quiet-luxury"))
        if not col_quiet:
            col_quiet = Collection(
                name="Quiet Luxury",
                slug="quiet-luxury",
                description="Tactile textures and understated elegance.",
            )
            db.add(col_quiet)

        db.flush()

        print("[INFO] Seeding Products...")
        products_data = [
            {
                "name": "Dawn Pleat Kurta Set",
                "slug": "dawn-pleat-kurta-set",
                "category": cat_kurtas,
                "collections": [col_new, col_everyday],
                "description": "An airy two-piece set crafted from fine Chanderi silk with delicate pin-tucks on the bodice and relaxed straight pants. Lined in soft mulmul for exceptional breathability and comfort throughout long celebrations.",
                "short_description": "Chanderi silk-cotton blend with delicate pleating and matching straight pants.",
                "brand": "Friend's Brand",
                "base_price": Decimal("3850.00"),
                "sale_price": Decimal("3250.00"),
                "sku": "FB-DPK-001",
                "gender": "women",
                "is_featured": True,
                "images": [
                    {"image_url": "https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=900&q=85", "alt_text": "Dawn Pleat Kurta Set in Sand", "is_primary": True, "sort_order": 0},
                    {"image_url": "https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=900&q=85", "alt_text": "Fabric detail of Dawn Pleat Kurta", "is_primary": False, "sort_order": 1},
                ],
                "variants": [
                    {"sku": "FB-DPK-SAND-XS", "size": "XS", "color": "Sand", "price": Decimal("3850.00"), "sale_price": Decimal("3250.00"), "stock_quantity": 8},
                    {"sku": "FB-DPK-SAND-S", "size": "S", "color": "Sand", "price": Decimal("3850.00"), "sale_price": Decimal("3250.00"), "stock_quantity": 14},
                    {"sku": "FB-DPK-SAND-M", "size": "M", "color": "Sand", "price": Decimal("3850.00"), "sale_price": Decimal("3250.00"), "stock_quantity": 12},
                    {"sku": "FB-DPK-SAND-L", "size": "L", "color": "Sand", "price": Decimal("3850.00"), "sale_price": Decimal("3250.00"), "stock_quantity": 10},
                    {"sku": "FB-DPK-SAND-XL", "size": "XL", "color": "Sand", "price": Decimal("3850.00"), "sale_price": Decimal("3250.00"), "stock_quantity": 6},
                    {"sku": "FB-DPK-IVORY-S", "size": "S", "color": "Ivory", "price": Decimal("3850.00"), "sale_price": Decimal("3250.00"), "stock_quantity": 9},
                    {"sku": "FB-DPK-IVORY-M", "size": "M", "color": "Ivory", "price": Decimal("3850.00"), "sale_price": Decimal("3250.00"), "stock_quantity": 11},
                ],
            },
            {
                "name": "Marigold Studio Kurta",
                "slug": "marigold-studio-kurta",
                "category": cat_kurtas,
                "collections": [col_new, col_quiet],
                "description": "Handspun organic cotton kurta naturally dyed in warm saffron tones. Features a mandarin collar, mother-of-pearl buttons, and side slit pockets.",
                "short_description": "Naturally dyed organic cotton kurta with hand-stitched detailing.",
                "brand": "Friend's Brand",
                "base_price": Decimal("2850.00"),
                "sale_price": None,
                "sku": "FB-MSK-002",
                "gender": "women",
                "is_featured": True,
                "images": [
                    {"image_url": "https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=900&q=85", "alt_text": "Marigold Studio Kurta in Saffron", "is_primary": True, "sort_order": 0},
                    {"image_url": "https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=900&q=85", "alt_text": "Back profile of Marigold Kurta", "is_primary": False, "sort_order": 1},
                ],
                "variants": [
                    {"sku": "FB-MSK-SAFF-S", "size": "S", "color": "Saffron", "price": Decimal("2850.00"), "stock_quantity": 10},
                    {"sku": "FB-MSK-SAFF-M", "size": "M", "color": "Saffron", "price": Decimal("2850.00"), "stock_quantity": 15},
                    {"sku": "FB-MSK-SAFF-L", "size": "L", "color": "Saffron", "price": Decimal("2850.00"), "stock_quantity": 8},
                ],
            },
            {
                "name": "Indigo Evening Overlayer",
                "slug": "indigo-evening-overlayer",
                "category": cat_tailoring,
                "collections": [col_everyday, col_quiet],
                "description": "Structured yet soft linen jacket with deep pockets and an unstructured drape. Pairs effortlessly over kurtas or contemporary separates.",
                "short_description": "Pure linen unstructured overlayer jacket in rich deep indigo.",
                "brand": "Friend's Brand",
                "base_price": Decimal("4450.00"),
                "sale_price": Decimal("3950.00"),
                "sku": "FB-IEO-003",
                "gender": "unisex",
                "is_featured": True,
                "images": [
                    {"image_url": "https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=900&q=85", "alt_text": "Indigo Evening Overlayer", "is_primary": True, "sort_order": 0},
                ],
                "variants": [
                    {"sku": "FB-IEO-IND-S", "size": "S", "color": "Midnight", "price": Decimal("4450.00"), "sale_price": Decimal("3950.00"), "stock_quantity": 7},
                    {"sku": "FB-IEO-IND-M", "size": "M", "color": "Midnight", "price": Decimal("4450.00"), "sale_price": Decimal("3950.00"), "stock_quantity": 9},
                    {"sku": "FB-IEO-IND-L", "size": "L", "color": "Midnight", "price": Decimal("4450.00"), "sale_price": Decimal("3950.00"), "stock_quantity": 5},
                ],
            },
            {
                "name": "Gulabi Silk Anarkali Set",
                "slug": "gulabi-silk-anarkali-set",
                "category": cat_occasion,
                "collections": [col_new],
                "description": "A graceful flowy Anarkali kurta in raw silk blend with subtle zari border work, accompanied by a lightweight Kota Doria dupatta and churidar.",
                "short_description": "Raw silk blend Anarkali with zari details and handcrafted dupatta.",
                "brand": "Friend's Brand",
                "base_price": Decimal("6200.00"),
                "sale_price": Decimal("5400.00"),
                "sku": "FB-GSA-004",
                "gender": "women",
                "is_featured": True,
                "images": [
                    {"image_url": "https://images.unsplash.com/photo-1609357605129-26f69add5d6e?auto=format&fit=crop&w=900&q=85", "alt_text": "Gulabi Silk Anarkali Set", "is_primary": True, "sort_order": 0},
                ],
                "variants": [
                    {"sku": "FB-GSA-ROSE-S", "size": "S", "color": "Rose", "price": Decimal("6200.00"), "sale_price": Decimal("5400.00"), "stock_quantity": 6},
                    {"sku": "FB-GSA-ROSE-M", "size": "M", "color": "Rose", "price": Decimal("6200.00"), "sale_price": Decimal("5400.00"), "stock_quantity": 8},
                    {"sku": "FB-GSA-ROSE-L", "size": "L", "color": "Rose", "price": Decimal("6200.00"), "sale_price": Decimal("5400.00"), "stock_quantity": 4},
                ],
            },
            {
                "name": "Earthy Khadi Co-ord Set",
                "slug": "earthy-khadi-coord-set",
                "category": cat_essentials,
                "collections": [col_everyday],
                "description": "Relaxed silhouette tunic with cropped wide-leg trousers in handwoven khadi cotton. The ideal outfit for mindful, unhurried days.",
                "short_description": "Handwoven khadi cotton relaxed top and wide-leg trouser set.",
                "brand": "Friend's Brand",
                "base_price": Decimal("3100.00"),
                "sale_price": None,
                "sku": "FB-EKC-005",
                "gender": "women",
                "is_featured": False,
                "images": [
                    {"image_url": "https://images.unsplash.com/photo-1550614000-4b9519e0927e?auto=format&fit=crop&w=900&q=85", "alt_text": "Earthy Khadi Co-ord Set", "is_primary": True, "sort_order": 0},
                ],
                "variants": [
                    {"sku": "FB-EKC-OLV-S", "size": "S", "color": "Olive", "price": Decimal("3100.00"), "stock_quantity": 12},
                    {"sku": "FB-EKC-OLV-M", "size": "M", "color": "Olive", "price": Decimal("3100.00"), "stock_quantity": 10},
                    {"sku": "FB-EKC-TERR-M", "size": "M", "color": "Terracotta", "price": Decimal("3100.00"), "stock_quantity": 14},
                ],
            },
        ]

        for pdata in products_data:
            existing = db.scalar(select(Product).where(Product.slug == pdata["slug"]))
            if not existing:
                prod = Product(
                    name=pdata["name"],
                    slug=pdata["slug"],
                    category_id=pdata["category"].id,
                    description=pdata["description"],
                    short_description=pdata["short_description"],
                    brand=pdata["brand"],
                    base_price=pdata["base_price"],
                    sale_price=pdata["sale_price"],
                    sku=pdata["sku"],
                    gender=pdata["gender"],
                    is_featured=pdata["is_featured"],
                    collections=pdata["collections"],
                )
                prod.images = [ProductImage(**img) for img in pdata["images"]]
                prod.variants = [ProductVariant(**var) for var in pdata["variants"]]
                db.add(prod)
                db.flush()

                # Add sample approved review for first product
                if prod.slug == "dawn-pleat-kurta-set" and customer:
                    db.add(
                        Review(
                            user_id=customer.id,
                            product_id=prod.id,
                            rating=5,
                            title="Exquisite drape and fabric quality",
                            comment="I wore this set for a family gathering and received so many compliments. The mulmul lining makes it completely breathable. Worth every rupee!",
                            is_verified_purchase=True,
                            is_approved=True,
                        )
                    )
                    db.add(Wishlist(user_id=customer.id, product_id=prod.id))

        print("[INFO] Seeding Coupons...")
        coupons = [
            {
                "code": "FIRSTLIGHT",
                "discount_type": DiscountType.PERCENTAGE,
                "discount_value": Decimal("15.00"),
                "minimum_order_amount": Decimal("2500.00"),
                "maximum_discount": Decimal("1500.00"),
                "usage_limit": 500,
                "start_date": date.today() - timedelta(days=10),
                "expiry_date": date.today() + timedelta(days=365),
                "is_active": True,
            },
            {
                "code": "WELCOME10",
                "discount_type": DiscountType.PERCENTAGE,
                "discount_value": Decimal("10.00"),
                "minimum_order_amount": Decimal("1000.00"),
                "maximum_discount": Decimal("500.00"),
                "usage_limit": 1000,
                "start_date": date.today() - timedelta(days=10),
                "expiry_date": date.today() + timedelta(days=365),
                "is_active": True,
            },
            {
                "code": "FESTIVE500",
                "discount_type": DiscountType.FIXED,
                "discount_value": Decimal("500.00"),
                "minimum_order_amount": Decimal("3000.00"),
                "maximum_discount": None,
                "usage_limit": 200,
                "start_date": date.today() - timedelta(days=10),
                "expiry_date": date.today() + timedelta(days=180),
                "is_active": True,
            },
        ]

        for cdata in coupons:
            if not db.scalar(select(Coupon).where(Coupon.code == cdata["code"])):
                db.add(Coupon(**cdata))

        print("[INFO] Seeding Testimonials...")
        testimonials = [
            {"customer_name": "Meera K.", "rating": 5, "message": "The kind of clothes that make getting dressed feel like a small ritual. Exceptional tailoring and comfort.", "sort_order": 1},
            {"customer_name": "Anika S.", "rating": 5, "message": "Beautifully made, easy to wear, and somehow looks even better after a long day of work.", "sort_order": 2},
            {"customer_name": "Rhea M.", "rating": 5, "message": "I wore the Dawn set to a wedding and then kept it in my weekly rotation. Timeless Indian wear.", "sort_order": 3},
        ]
        for tdata in testimonials:
            if not db.scalar(select(Testimonial).where(Testimonial.customer_name == tdata["customer_name"])):
                db.add(Testimonial(**tdata, is_active=True))

        print("[INFO] Seeding Sample Contact Messages...")
        sample_contacts = [
            {"name": "Pooja Sharma", "email": "pooja.sharma@example.com", "phone": "+91 99887 76655", "subject": "Size guidance for Dawn Set", "message": "Hi, I am usually between sizes S and M in ethnic wear. Should I size up or down for this set?", "status": ContactStatus.NEW},
            {"name": "Vikram Mehta", "email": "vikram.mehta@example.com", "phone": "+91 91234 56780", "subject": "Custom sizing inquiry", "message": "Do you offer custom sleeve lengths for the Indigo Overlayer jacket?", "status": ContactStatus.IN_PROGRESS},
        ]
        for msg in sample_contacts:
            if not db.scalar(select(ContactMessage).where(ContactMessage.email == msg["email"])):
                db.add(ContactMessage(**msg))

        db.commit()
        print("[SUCCESS] Database seeding completed successfully!")
        print("   Default Admin Account: admin@friendsbrand.com / admin123456")
        print("   Default Customer Account: customer@example.com / customer123456")
        print("   Active Coupon: FIRSTLIGHT (15% off orders over Rs. 2,500)")


if __name__ == "__main__":
    seed_database()
