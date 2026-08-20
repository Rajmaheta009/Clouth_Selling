from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

from app.models.marketing import DiscountType


class CouponCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    discount_type: DiscountType = DiscountType.PERCENTAGE
    discount_value: Decimal = Field(gt=0, decimal_places=2)
    minimum_order_amount: Decimal = Field(default=Decimal("0.00"), ge=0, decimal_places=2)
    maximum_discount: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    usage_limit: int | None = Field(default=None, gt=0)
    start_date: date | None = None
    expiry_date: date | None = None
    is_active: bool = True


class CouponUpdateRequest(BaseModel):
    discount_type: DiscountType | None = None
    discount_value: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    minimum_order_amount: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    maximum_discount: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    usage_limit: int | None = None
    start_date: date | None = None
    expiry_date: date | None = None
    is_active: bool | None = None


class CouponResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    discount_type: DiscountType
    discount_value: Decimal
    minimum_order_amount: Decimal
    maximum_discount: Decimal | None = None
    usage_limit: int | None = None
    used_count: int = 0
    start_date: date | None = None
    expiry_date: date | None = None
    is_active: bool
    created_at: datetime | None = None
