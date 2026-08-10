from decimal import Decimal

from pydantic import BaseModel, Field


class PaymentCreateRequest(BaseModel):
    order_id: int = Field(gt=0)


class PaymentCreateResponse(BaseModel):
    payment_id: int
    gateway_order_id: str | None
    amount: Decimal
    currency: str
    public_key: str | None


class PaymentVerifyRequest(BaseModel):
    order_id: int = Field(gt=0)
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str
