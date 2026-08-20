from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.marketing import ContactStatus
from app.schemas.catalog import ProductResponse


class WishlistResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    product: ProductResponse | None = None


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    title: str | None = Field(default=None, max_length=160)
    comment: str = Field(min_length=3, max_length=4000)


class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    rating: int
    title: str | None
    comment: str
    is_verified_purchase: bool
    created_at: object


class ContactCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=320)
    phone: str | None = Field(default=None, max_length=32)
    subject: str = Field(min_length=2, max_length=180)
    message: str = Field(min_length=5, max_length=5000)


class ContactMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    phone: str | None = None
    subject: str
    message: str
    admin_reply: str | None = None
    status: ContactStatus
    created_at: datetime | None = None


class ContactStatusUpdate(BaseModel):
    status: ContactStatus


class ContactReplyRequest(BaseModel):
    reply: str = Field(min_length=1, max_length=5000)
    status: ContactStatus = ContactStatus.RESOLVED


class AdminReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    user_id: int
    rating: int
    title: str | None = None
    comment: str
    is_verified_purchase: bool
    is_approved: bool
    created_at: datetime | None = None
    product_name: str | None = None
    user_name: str | None = None


class ReviewStatusUpdate(BaseModel):
    is_approved: bool
