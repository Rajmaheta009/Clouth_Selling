from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.catalog import Product, ProductVariant
from app.models.commerce import Order, OrderItem, OrderStatus
from app.models.engagement import Review, Wishlist
from app.models.marketing import ContactMessage
from app.models.user import User
from app.schemas.engagement import ContactCreate, ReviewCreate


class EngagementError(Exception):
    pass


def list_wishlist(db: Session, user_id: int) -> list[Wishlist]:
    return list(db.scalars(select(Wishlist).where(Wishlist.user_id == user_id).options(selectinload(Wishlist.product))))


def add_wishlist(db: Session, user_id: int, product_id: int) -> Wishlist:
    if not db.get(Product, product_id):
        raise EngagementError("Product not found")
    existing = db.scalar(select(Wishlist).where(Wishlist.user_id == user_id, Wishlist.product_id == product_id))
    if existing:
        return existing
    item = Wishlist(user_id=user_id, product_id=product_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def remove_wishlist(db: Session, user_id: int, product_id: int) -> None:
    item = db.scalar(select(Wishlist).where(Wishlist.user_id == user_id, Wishlist.product_id == product_id))
    if item:
        db.delete(item)
        db.commit()


def list_reviews(db: Session, product_id: int) -> list[Review]:
    return list(db.scalars(select(Review).where(Review.product_id == product_id, Review.is_approved.is_(True)).order_by(Review.created_at.desc())))


def add_review(db: Session, user: User, product_id: int, payload: ReviewCreate) -> Review:
    if not db.get(Product, product_id):
        raise EngagementError("Product not found")
    order = db.scalar(select(Order).where(Order.user_id == user.id, Order.status == OrderStatus.DELIVERED, Order.items.any(OrderItem.product_variant.has(ProductVariant.product_id == product_id))))
    review = Review(user_id=user.id, product_id=product_id, order_id=order.id if order else None, rating=payload.rating, title=payload.title, comment=payload.comment, is_verified_purchase=order is not None, is_approved=False)
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


def create_contact(db: Session, payload: ContactCreate) -> ContactMessage:
    message = ContactMessage(**payload.model_dump())
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
