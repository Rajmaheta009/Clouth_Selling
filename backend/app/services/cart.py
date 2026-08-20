from decimal import Decimal
from uuid import uuid4

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.commerce import Cart, CartItem
from app.repositories.cart import get_cart, get_cart_item, get_variant
from app.schemas.cart import CartItemCreate, CartItemUpdate, CartResponse


class CartError(Exception):
    pass


def _unit_price(variant) -> Decimal:
    return variant.sale_price if variant.sale_price is not None else variant.price


def _merge_guest_cart(db: Session, user_cart: Cart, guest_cart: Cart) -> None:
    for guest_item in list(guest_cart.items):
        variant = guest_item.product_variant
        if not variant or not variant.is_active or not variant.product.is_active:
            continue
        existing = next((item for item in user_cart.items if item.product_variant_id == guest_item.product_variant_id), None)
        if existing:
            new_quantity = min(existing.quantity + guest_item.quantity, variant.stock_quantity)
            existing.quantity = max(1, new_quantity)
            existing.price = _unit_price(variant)
        else:
            quantity = min(guest_item.quantity, variant.stock_quantity)
            if quantity > 0:
                user_cart.items.append(CartItem(product_variant_id=variant.id, quantity=quantity, price=_unit_price(variant)))
    db.delete(guest_cart)
    db.flush()


def _get_or_create_cart(db: Session, *, user_id: int | None, session_id: str | None) -> Cart:
    if user_id is not None:
        user_cart = get_cart(db, user_id=user_id, session_id=None)
        if session_id:
            guest_cart = get_cart(db, user_id=None, session_id=session_id)
            if guest_cart and (user_cart is None or guest_cart.id != user_cart.id):
                if user_cart is None:
                    guest_cart.user_id = user_id
                    guest_cart.session_id = None
                    db.flush()
                    return guest_cart
                _merge_guest_cart(db, user_cart, guest_cart)
        if user_cart:
            return user_cart
        user_cart = Cart(user_id=user_id, session_id=None)
        db.add(user_cart)
        db.flush()
        return user_cart

    if session_id:
        guest_cart = get_cart(db, user_id=None, session_id=session_id)
        if guest_cart:
            return guest_cart
    else:
        session_id = uuid4().hex

    guest_cart = Cart(user_id=None, session_id=session_id)
    db.add(guest_cart)
    db.flush()
    return guest_cart


def _response(cart: Cart) -> CartResponse:
    items = [
        {
            "id": item.id,
            "quantity": item.quantity,
            "price": item.price,
            "product_variant": item.product_variant,
            "subtotal": item.price * item.quantity,
        }
        for item in cart.items
    ]
    return CartResponse(
        id=cart.id,
        session_id=cart.session_id,
        items=items,
        subtotal=sum((item["subtotal"] for item in items), Decimal("0.00")),
        item_count=sum(item["quantity"] for item in items),
    )


def get_or_create(db: Session, *, user_id: int | None, session_id: str | None) -> CartResponse:
    cart = _get_or_create_cart(db, user_id=user_id, session_id=session_id)
    db.commit()
    target_session = cart.session_id if user_id is None else None
    cart = get_cart(db, user_id=user_id, session_id=target_session)
    return _response(cart)


def add_item(db: Session, *, user_id: int | None, session_id: str | None, payload: CartItemCreate) -> CartResponse:
    cart = _get_or_create_cart(db, user_id=user_id, session_id=session_id)
    variant = get_variant(db, payload.product_variant_id)
    if not variant or not variant.is_active or not variant.product.is_active:
        raise CartError("Product variant not found")
    existing = next((item for item in cart.items if item.product_variant_id == variant.id), None)
    new_quantity = (existing.quantity if existing else 0) + payload.quantity
    if new_quantity > variant.stock_quantity:
        raise CartError("Requested quantity is not available")
    if existing:
        existing.quantity = new_quantity
        existing.price = _unit_price(variant)
    else:
        cart.items.append(CartItem(product_variant_id=variant.id, quantity=payload.quantity, price=_unit_price(variant)))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise CartError("Unable to update cart") from exc
    target_session = cart.session_id if user_id is None else None
    return get_or_create(db, user_id=user_id, session_id=target_session)


def update_item(db: Session, *, user_id: int | None, session_id: str | None, item_id: int, payload: CartItemUpdate) -> CartResponse:
    cart = _get_or_create_cart(db, user_id=user_id, session_id=session_id)
    item = get_cart_item(db, cart.id, item_id)
    if not item:
        raise CartError("Cart item not found")
    variant = item.product_variant
    if payload.quantity > variant.stock_quantity:
        raise CartError("Requested quantity is not available")
    item.quantity = payload.quantity
    item.price = _unit_price(variant)
    db.commit()
    target_session = cart.session_id if user_id is None else None
    return get_or_create(db, user_id=user_id, session_id=target_session)


def remove_item(db: Session, *, user_id: int | None, session_id: str | None, item_id: int) -> CartResponse:
    cart = _get_or_create_cart(db, user_id=user_id, session_id=session_id)
    item = get_cart_item(db, cart.id, item_id)
    if not item:
        raise CartError("Cart item not found")
    db.delete(item)
    db.commit()
    target_session = cart.session_id if user_id is None else None
    return get_or_create(db, user_id=user_id, session_id=target_session)


def clear(db: Session, *, user_id: int | None, session_id: str | None) -> None:
    if user_id is not None:
        user_cart = get_cart(db, user_id=user_id, session_id=None)
        if user_cart:
            db.delete(user_cart)
    if session_id:
        guest_cart = get_cart(db, user_id=None, session_id=session_id)
        if guest_cart:
            db.delete(guest_cart)
    db.commit()
