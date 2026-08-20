from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.v1.dependencies import get_db, require_roles
from app.models.catalog import Category, Collection, Product, ProductImage, ProductVariant
from app.models.commerce import Inventory, Order, OrderStatus
from app.models.engagement import Review
from app.models.marketing import ContactMessage, ContactStatus, Coupon
from app.models.user import User, UserRole
from app.repositories.catalog import _product_options
from app.schemas.auth import UserResponse
from app.schemas.catalog import ProductCreate, ProductResponse, ProductUpdate, ProductVariantResponse
from app.schemas.engagement import (
    AdminReviewResponse,
    ContactMessageResponse,
    ContactReplyRequest,
    ContactStatusUpdate,
    ReviewStatusUpdate,
)
from app.schemas.marketing import CouponCreateRequest, CouponResponse, CouponUpdateRequest
from app.schemas.orders import OrderResponse

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])


class InventoryStockUpdate(BaseModel):
    stock_quantity: int = Field(ge=0)


class DashboardMetrics(BaseModel):
    revenue: Decimal
    orders: int
    customers: int
    products: int
    pending_orders: int
    low_stock_variants: int
    pending_reviews: int
    new_inquiries: int


class DashboardResponse(BaseModel):
    success: bool = True
    message: str = "Dashboard loaded"
    data: DashboardMetrics


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db)) -> DashboardResponse:
    revenue = db.scalar(select(func.coalesce(func.sum(Order.total_amount), 0)).where(Order.status != OrderStatus.CANCELLED)) or Decimal("0.00")
    metrics = DashboardMetrics(
        revenue=revenue,
        orders=db.scalar(select(func.count(Order.id))) or 0,
        customers=db.scalar(select(func.count(User.id)).where(User.role == UserRole.CUSTOMER)) or 0,
        products=db.scalar(select(func.count(Product.id)).where(Product.is_active.is_(True))) or 0,
        pending_orders=db.scalar(select(func.count(Order.id)).where(Order.status == OrderStatus.PENDING)) or 0,
        low_stock_variants=db.scalar(select(func.count(ProductVariant.id)).where(ProductVariant.stock_quantity <= 5, ProductVariant.is_active.is_(True))) or 0,
        pending_reviews=db.scalar(select(func.count(Review.id)).where(Review.is_approved.is_(False))) or 0,
        new_inquiries=db.scalar(select(func.count(ContactMessage.id)).where(ContactMessage.status == ContactStatus.NEW)) or 0,
    )
    return DashboardResponse(data=metrics)


# ==========================================
# PRODUCT MANAGEMENT (CRUD)
# ==========================================

@router.get("/products", response_model=list[ProductResponse])
def admin_products(db: Session = Depends(get_db)) -> list[ProductResponse]:
    return list(db.scalars(select(Product).options(*_product_options()).order_by(Product.created_at.desc()).limit(200)).unique())


@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def admin_create_product(payload: ProductCreate, db: Session = Depends(get_db)) -> ProductResponse:
    existing_slug = db.scalar(select(Product).where(Product.slug == payload.slug))
    if existing_slug:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A product with this slug already exists")

    product = Product(
        name=payload.name,
        slug=payload.slug,
        category_id=payload.category_id,
        description=payload.description,
        short_description=payload.short_description,
        brand=payload.brand,
        base_price=payload.base_price,
        sale_price=payload.sale_price,
        sku=payload.sku,
        gender=payload.gender,
        is_featured=payload.is_featured,
        is_active=payload.is_active,
    )

    if payload.collection_ids:
        collections = list(db.scalars(select(Collection).where(Collection.id.in_(payload.collection_ids))))
        product.collections = collections

    if payload.images:
        product.images = [ProductImage(**img.model_dump()) for img in payload.images]

    if payload.variants:
        variants = []
        for var_data in payload.variants:
            variant = ProductVariant(**var_data.model_dump())
            variant.inventory = Inventory(quantity=var_data.stock_quantity)
            variants.append(variant)
        product.variants = variants

    db.add(product)
    db.commit()
    db.refresh(product)
    return db.scalar(select(Product).where(Product.id == product.id).options(*_product_options()))


@router.put("/products/{product_id}", response_model=ProductResponse)
def admin_update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)) -> ProductResponse:
    product = db.scalar(select(Product).where(Product.id == product_id).options(*_product_options()))
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    update_dict = payload.model_dump(exclude_unset=True)
    images_data = update_dict.pop("images", None)
    variants_data = update_dict.pop("variants", None)
    collection_ids = update_dict.pop("collection_ids", None)

    for field, val in update_dict.items():
        setattr(product, field, val)

    if collection_ids is not None:
        collections = list(db.scalars(select(Collection).where(Collection.id.in_(collection_ids))))
        product.collections = collections

    if images_data is not None:
        product.images.clear()
        for img in images_data:
            product.images.append(ProductImage(**img))

    if variants_data is not None:
        # Update or replace variants
        product.variants.clear()
        for var in variants_data:
            new_var = ProductVariant(**var)
            new_var.inventory = Inventory(quantity=var["stock_quantity"])
            product.variants.append(new_var)

    db.commit()
    db.refresh(product)
    return db.scalar(select(Product).where(Product.id == product_id).options(*_product_options()))


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_product(product_id: int, db: Session = Depends(get_db)) -> None:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    product.is_active = False
    db.commit()


# ==========================================
# INVENTORY & STOCK
# ==========================================

@router.get("/inventory", response_model=list[ProductVariantResponse])
def admin_inventory(db: Session = Depends(get_db)) -> list[ProductVariantResponse]:
    return list(db.scalars(select(ProductVariant).where(ProductVariant.is_active.is_(True)).order_by(ProductVariant.stock_quantity)))


@router.put("/inventory/{variant_id}", response_model=ProductVariantResponse)
def admin_update_inventory(variant_id: int, payload: InventoryStockUpdate, db: Session = Depends(get_db)) -> ProductVariantResponse:
    variant = db.get(ProductVariant, variant_id)
    if not variant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Variant not found")
    variant.stock_quantity = payload.stock_quantity
    if variant.inventory:
        variant.inventory.quantity = payload.stock_quantity
    else:
        variant.inventory = Inventory(quantity=payload.stock_quantity)
    db.commit()
    db.refresh(variant)
    return variant


# ==========================================
# ORDERS & CUSTOMERS
# ==========================================

@router.get("/orders", response_model=list[OrderResponse])
def admin_orders(db: Session = Depends(get_db)) -> list[OrderResponse]:
    return list(db.scalars(select(Order).options(selectinload(Order.items), selectinload(Order.shipping_address)).order_by(Order.created_at.desc()).limit(150)))


@router.get("/customers", response_model=list[UserResponse])
def admin_customers(db: Session = Depends(get_db)) -> list[UserResponse]:
    return list(db.scalars(select(User).where(User.role == UserRole.CUSTOMER).order_by(User.created_at.desc()).limit(150)))


# ==========================================
# REVIEWS & CUSTOMER FEEDBACK
# ==========================================

@router.get("/reviews", response_model=list[AdminReviewResponse])
def admin_reviews(db: Session = Depends(get_db)) -> list[AdminReviewResponse]:
    reviews = list(db.scalars(select(Review).options(selectinload(Review.product), selectinload(Review.user)).order_by(Review.created_at.desc()).limit(200)))
    result = []
    for r in reviews:
        result.append(
            AdminReviewResponse(
                id=r.id,
                product_id=r.product_id,
                user_id=r.user_id,
                rating=r.rating,
                title=r.title,
                comment=r.comment,
                is_verified_purchase=r.is_verified_purchase,
                is_approved=r.is_approved,
                created_at=r.created_at,
                product_name=r.product.name if r.product else None,
                user_name=r.user.name if r.user else None,
            )
        )
    return result


@router.put("/reviews/{review_id}/status", response_model=AdminReviewResponse)
def admin_update_review_status(review_id: int, payload: ReviewStatusUpdate, db: Session = Depends(get_db)) -> AdminReviewResponse:
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    review.is_approved = payload.is_approved
    db.commit()
    db.refresh(review)
    return AdminReviewResponse(
        id=review.id,
        product_id=review.product_id,
        user_id=review.user_id,
        rating=review.rating,
        title=review.title,
        comment=review.comment,
        is_verified_purchase=review.is_verified_purchase,
        is_approved=review.is_approved,
        created_at=review.created_at,
        product_name=review.product.name if review.product else None,
        user_name=review.user.name if review.user else None,
    )


@router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_review(review_id: int, db: Session = Depends(get_db)) -> None:
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    db.delete(review)
    db.commit()


# ==========================================
# CUSTOMER INQUIRIES & SUPPORT
# ==========================================

@router.get("/contacts", response_model=list[ContactMessageResponse])
def admin_contacts(db: Session = Depends(get_db)) -> list[ContactMessageResponse]:
    return list(db.scalars(select(ContactMessage).order_by(ContactMessage.created_at.desc()).limit(150)))


@router.put("/contacts/{contact_id}/status", response_model=ContactMessageResponse)
def admin_update_contact_status(contact_id: int, payload: ContactStatusUpdate, db: Session = Depends(get_db)) -> ContactMessageResponse:
    contact = db.get(ContactMessage, contact_id)
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    contact.status = payload.status
    db.commit()
    db.refresh(contact)
    return contact


@router.put("/contacts/{contact_id}/reply", response_model=ContactMessageResponse)
def admin_reply_contact(contact_id: int, payload: ContactReplyRequest, db: Session = Depends(get_db)) -> ContactMessageResponse:
    contact = db.get(ContactMessage, contact_id)
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    contact.admin_reply = payload.reply
    contact.status = payload.status
    db.commit()
    db.refresh(contact)
    return contact


# ==========================================
# COUPONS & PROMOTIONS
# ==========================================

@router.get("/coupons", response_model=list[CouponResponse])
def admin_list_coupons(db: Session = Depends(get_db)) -> list[CouponResponse]:
    return list(db.scalars(select(Coupon).order_by(Coupon.created_at.desc()).limit(100)))


@router.post("/coupons", response_model=CouponResponse, status_code=status.HTTP_201_CREATED)
def admin_create_coupon(payload: CouponCreateRequest, db: Session = Depends(get_db)) -> CouponResponse:
    code = payload.code.strip().upper()
    existing = db.scalar(select(Coupon).where(Coupon.code == code))
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coupon code already exists")
    coupon = Coupon(**payload.model_dump())
    coupon.code = code
    db.add(coupon)
    db.commit()
    db.refresh(coupon)
    return coupon


@router.put("/coupons/{coupon_id}", response_model=CouponResponse)
def admin_update_coupon(coupon_id: int, payload: CouponUpdateRequest, db: Session = Depends(get_db)) -> CouponResponse:
    coupon = db.get(Coupon, coupon_id)
    if not coupon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(coupon, key, value)
    db.commit()
    db.refresh(coupon)
    return coupon


@router.delete("/coupons/{coupon_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_coupon(coupon_id: int, db: Session = Depends(get_db)) -> None:
    coupon = db.get(Coupon, coupon_id)
    if not coupon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found")
    db.delete(coupon)
    db.commit()
