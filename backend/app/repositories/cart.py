from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.catalog import Product, ProductVariant
from app.models.commerce import Cart, CartItem


def get_cart(db: Session, *, user_id: int | None, session_id: str | None) -> Cart | None:
    if user_id is not None:
        query = select(Cart).where(Cart.user_id == user_id).order_by(Cart.updated_at.desc())
    elif session_id:
        query = select(Cart).where(Cart.session_id == session_id, Cart.user_id.is_(None)).order_by(Cart.updated_at.desc())
    else:
        return None
    query = query.options(selectinload(Cart.items).selectinload(CartItem.product_variant).selectinload(ProductVariant.product))
    return db.scalars(query).first()


def get_cart_item(db: Session, cart_id: int, item_id: int) -> CartItem | None:
    query = select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart_id).options(selectinload(CartItem.product_variant).selectinload(ProductVariant.product))
    return db.scalar(query)


def get_variant(db: Session, variant_id: int) -> ProductVariant | None:
    return db.scalar(select(ProductVariant).where(ProductVariant.id == variant_id).options(selectinload(ProductVariant.product)))
