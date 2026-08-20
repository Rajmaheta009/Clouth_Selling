from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from app.models.commerce import OrderStatus, PaymentStatus


class PaymentMethod(StrEnum):
    COD = "cod"
    RAZORPAY = "razorpay"


class ShippingAddressInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=7, max_length=32)
    address_line1: str = Field(min_length=3, max_length=255)
    address_line2: str | None = Field(default=None, max_length=255)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    postal_code: str = Field(min_length=3, max_length=20)
    country: str = Field(default="India", min_length=2, max_length=100)


class AddressResponse(ShippingAddressInput):
    model_config = ConfigDict(from_attributes=True)
    id: int


class OrderCreate(BaseModel):
    shipping_address: ShippingAddressInput
    payment_method: PaymentMethod = PaymentMethod.COD
    coupon_code: str | None = Field(default=None, max_length=40)
    idempotency_key: str = Field(min_length=12, max_length=40)


class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    sku: str
    quantity: int
    price: Decimal
    subtotal: Decimal


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_number: str
    status: OrderStatus
    subtotal: Decimal
    discount: Decimal
    shipping_charge: Decimal
    tax: Decimal
    total_amount: Decimal
    payment_status: PaymentStatus
    payment_method: str | None
    created_at: datetime | None = None
    shipping_address: AddressResponse | None = None
    items: list[OrderItemResponse] = []


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class CouponValidateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    subtotal: Decimal = Field(ge=0)


class CouponValidateResponse(BaseModel):
    valid: bool
    code: str | None = None
    discount: Decimal = Decimal("0.00")
    message: str
