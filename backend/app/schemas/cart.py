from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CartItemCreate(BaseModel):
    product_variant_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=20)


class CartItemUpdate(BaseModel):
    quantity: int = Field(gt=0, le=20)


class CartProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class CartVariantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    size: str
    color: str
    price: Decimal
    sale_price: Decimal | None
    product: CartProductResponse


class CartItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quantity: int
    price: Decimal
    product_variant: CartVariantResponse
    subtotal: Decimal


class CartResponse(BaseModel):
    id: int
    session_id: str | None
    items: list[CartItemResponse]
    subtotal: Decimal
    item_count: int
