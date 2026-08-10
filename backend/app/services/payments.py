from datetime import UTC, datetime
import hmac
import hashlib

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.commerce import Order, Payment, PaymentStatus

try:
    import razorpay
except ImportError:
    razorpay = None


class PaymentError(Exception):
    pass


def create_payment(db: Session, order: Order) -> Payment:
    if order.payment_method != "razorpay":
        raise PaymentError("This order does not use Razorpay")
    if razorpay is None or not settings.razorpay_key_id or not settings.razorpay_key_secret:
        raise PaymentError("Razorpay is not configured")
    client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))
    gateway_order = client.order.create({"amount": int(order.total_amount * 100), "currency": "INR", "receipt": order.order_number})
    payment = Payment(order_id=order.id, gateway_order_id=gateway_order["id"], amount=order.total_amount, currency="INR", status=PaymentStatus.PENDING, payment_gateway="razorpay")
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def verify_payment(db: Session, order: Order, request) -> Payment:
    payment = db.scalar(select(Payment).where(Payment.order_id == order.id, Payment.gateway_order_id == request.razorpay_order_id))
    if not payment:
        raise PaymentError("Payment record not found")
    if razorpay is None or not settings.razorpay_key_secret:
        raise PaymentError("Razorpay is not configured")
    try:
        razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret)).utility.verify_payment_signature({"razorpay_order_id": request.razorpay_order_id, "razorpay_payment_id": request.razorpay_payment_id, "razorpay_signature": request.razorpay_signature})
    except Exception as exc:
        payment.status = PaymentStatus.FAILED
        db.commit()
        raise PaymentError("Payment verification failed") from exc
    payment.transaction_id = request.razorpay_payment_id
    payment.status = PaymentStatus.PAID
    payment.payment_method = "razorpay"
    payment.paid_at = datetime.now(UTC)
    order.payment_status = PaymentStatus.PAID
    db.commit()
    db.refresh(payment)
    return payment


def verify_webhook_signature(body: bytes, signature: str) -> bool:
    if not settings.razorpay_webhook_secret or not signature:
        return False
    digest = hmac.new(settings.razorpay_webhook_secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(digest, signature)
