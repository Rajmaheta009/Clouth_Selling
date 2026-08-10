from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.v1.dependencies import get_current_user, get_db
from app.core.config import settings
from app.models.user import User
from app.schemas.payments import PaymentCreateRequest, PaymentCreateResponse, PaymentVerifyRequest
from app.services.orders import get_order
from app.services.payments import PaymentError, create_payment, verify_payment, verify_webhook_signature

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/create", response_model=PaymentCreateResponse)
def payment_create(payload: PaymentCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> PaymentCreateResponse:
    order = get_order(db, payload.order_id, user.id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    try:
        payment = create_payment(db, order)
    except PaymentError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return PaymentCreateResponse(payment_id=payment.id, gateway_order_id=payment.gateway_order_id, amount=payment.amount, currency=payment.currency, public_key=settings.razorpay_key_id or None)


@router.post("/verify")
def payment_verify(payload: PaymentVerifyRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict[str, object]:
    order = get_order(db, payload.order_id, user.id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    try:
        verify_payment(db, order, payload)
    except PaymentError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return {"success": True, "message": "Payment verified", "data": None}


@router.post("/webhook", status_code=status.HTTP_204_NO_CONTENT)
async def payment_webhook(request: Request, db: Session = Depends(get_db)) -> None:
    body = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")
    if not verify_webhook_signature(body, signature):
        raise HTTPException(status_code=400, detail="Invalid webhook signature")
