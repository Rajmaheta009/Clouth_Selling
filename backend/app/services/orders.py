from datetime import UTC, date, datetime
from decimal import Decimal, ROUND_HALF_UP
from secrets import token_hex

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.catalog import ProductVariant
from app.models.commerce import Cart, CartItem, Order, OrderItem, OrderStatus, PaymentStatus
from app.models.marketing import Coupon, DiscountType
from app.models.user import Address, User
from app.schemas.orders import CouponValidateResponse, OrderCreate


class OrderError(Exception):
    pass


def _discount(coupon: Coupon | None, subtotal: Decimal) -> Decimal:
    if not coupon or not coupon.is_active:
        return Decimal("0.00")
    today = date.today()
    if (coupon.start_date and coupon.start_date > today) or (coupon.expiry_date and coupon.expiry_date < today):
        return Decimal("0.00")
    if coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
        return Decimal("0.00")
    if subtotal < coupon.minimum_order_amount:
        return Decimal("0.00")
    discount = subtotal * coupon.discount_value / Decimal("100") if coupon.discount_type == DiscountType.PERCENTAGE else coupon.discount_value
    if coupon.maximum_discount is not None:
        discount = min(discount, coupon.maximum_discount)
    return min(discount, subtotal).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def validate_coupon(db: Session, code: str, subtotal: Decimal) -> CouponValidateResponse:
    coupon = db.scalar(select(Coupon).where(Coupon.code == code.strip().upper()))
    discount = _discount(coupon, subtotal)
    if discount == 0:
        return CouponValidateResponse(valid=False, message="Coupon is invalid or does not apply")
    return CouponValidateResponse(valid=True, code=coupon.code, discount=discount, message="Coupon applied")


def create_order(db: Session, user: User, payload: OrderCreate) -> Order:
    existing = db.scalar(select(Order).where(Order.user_id == user.id, Order.order_number == payload.idempotency_key).options(selectinload(Order.items), selectinload(Order.shipping_address)))
    if existing:
        return existing
    cart = db.scalars(select(Cart).where(Cart.user_id == user.id).options(selectinload(Cart.items).selectinload(CartItem.product_variant).selectinload(ProductVariant.product)).order_by(Cart.updated_at.desc())).first()
    if not cart or not cart.items:
        raise OrderError("Your cart is empty")
    subtotal = Decimal("0.00")
    for item in cart.items:
        variant = item.product_variant
        if not variant.is_active or not variant.product.is_active or item.quantity > variant.stock_quantity:
            raise OrderError("One or more items are no longer available")
        item.price = variant.sale_price if variant.sale_price is not None else variant.price
        subtotal += item.price * item.quantity
        variant.stock_quantity -= item.quantity
        if variant.inventory:
            variant.inventory.quantity = max(0, variant.inventory.quantity - item.quantity)
    coupon = db.scalar(select(Coupon).where(Coupon.code == payload.coupon_code.strip().upper())) if payload.coupon_code else None
    discount = _discount(coupon, subtotal)
    shipping = Decimal("0.00") if subtotal - discount >= Decimal("2500") else Decimal("100.00")
    tax = ((subtotal - discount) * Decimal("0.05")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total = subtotal - discount + shipping + tax
    address = Address(user_id=user.id, **payload.shipping_address.model_dump(), is_default=False)
    order = Order(user_id=user.id, order_number=payload.idempotency_key, status=OrderStatus.PENDING, subtotal=subtotal, discount=discount, shipping_charge=shipping, tax=tax, total_amount=total, payment_method=payload.payment_method.value, payment_status=PaymentStatus.PENDING)
    db.add(address)
    db.flush()
    order.shipping_address_id = address.id
    order.items = [OrderItem(product_variant_id=item.product_variant_id, product_name=item.product_variant.product.name, sku=item.product_variant.sku, quantity=item.quantity, price=item.price, subtotal=item.price * item.quantity) for item in cart.items]
    if coupon and discount:
        coupon.used_count += 1
    db.add(order)
    for item in list(cart.items):
        db.delete(item)
    cart.items.clear()
    db.commit()
    return get_order(db, order.id)  # type: ignore[return-value]


def list_orders(db: Session, user_id: int) -> list[Order]:
    return list(db.scalars(select(Order).where(Order.user_id == user_id).options(selectinload(Order.items), selectinload(Order.shipping_address)).order_by(Order.created_at.desc())))


def get_order(db: Session, order_id: int, user_id: int | None = None) -> Order | None:
    query = select(Order).where(Order.id == order_id).options(selectinload(Order.items), selectinload(Order.shipping_address))
    if user_id is not None:
        query = query.where(Order.user_id == user_id)
    return db.scalar(query)


def update_order_status_service(db: Session, order_id: int, new_status: OrderStatus) -> Order:
    order = get_order(db, order_id)
    if not order:
        raise OrderError("Order not found")
    old_status = order.status
    order.status = new_status
    if new_status == OrderStatus.CANCELLED and old_status != OrderStatus.CANCELLED:
        for item in order.items:
            variant = db.get(ProductVariant, item.product_variant_id)
            if variant:
                variant.stock_quantity += item.quantity
                if variant.inventory:
                    variant.inventory.quantity += item.quantity
    db.commit()
    db.refresh(order)
    return order
