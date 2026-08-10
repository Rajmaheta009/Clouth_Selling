from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class CategoryBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=140, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = None
    image_url: str | None = None
    parent_id: int | None = Field(default=None, gt=0)
    is_active: bool = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    slug: str | None = Field(default=None, min_length=2, max_length=140, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = None
    image_url: str | None = None
    parent_id: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class CategoryResponse(CategoryBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CollectionBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=140, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = None
    image_url: str | None = None
    is_active: bool = True


class CollectionCreate(CollectionBase):
    pass


class CollectionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    slug: str | None = Field(default=None, min_length=2, max_length=140, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = None
    image_url: str | None = None
    is_active: bool | None = None


class CollectionResponse(CollectionBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProductImageInput(BaseModel):
    image_url: str = Field(min_length=1)
    alt_text: str | None = Field(default=None, max_length=255)
    sort_order: int = Field(default=0, ge=0)
    is_primary: bool = False


class ProductImageResponse(ProductImageInput):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProductVariantInput(BaseModel):
    sku: str = Field(min_length=2, max_length=80)
    size: str = Field(min_length=1, max_length=32)
    color: str = Field(min_length=1, max_length=64)
    price: Decimal = Field(ge=0, decimal_places=2)
    sale_price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    stock_quantity: int = Field(default=0, ge=0)
    weight: Decimal | None = Field(default=None, ge=0, decimal_places=3)
    is_active: bool = True

    @model_validator(mode="after")
    def validate_sale_price(self) -> "ProductVariantInput":
        if self.sale_price is not None and self.sale_price > self.price:
            raise ValueError("sale_price cannot exceed price")
        return self


class ProductVariantResponse(ProductVariantInput):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProductBase(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    name: str = Field(min_length=2, max_length=180)
    slug: str = Field(min_length=2, max_length=200, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str = Field(min_length=1)
    short_description: str | None = Field(default=None, max_length=500)
    brand: str = Field(default="Friend's Brand", min_length=1, max_length=120)
    base_price: Decimal = Field(ge=0, decimal_places=2)
    sale_price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    sku: str = Field(min_length=2, max_length=80)
    gender: str | None = Field(default=None, max_length=32)
    is_featured: bool = False
    is_active: bool = True
    images: list[ProductImageInput] = Field(default_factory=list)
    variants: list[ProductVariantInput] = Field(default_factory=list)
    collection_ids: list[int] = Field(default_factory=list)

    @field_validator("collection_ids")
    @classmethod
    def unique_collection_ids(cls, value: list[int]) -> list[int]:
        if len(value) != len(set(value)):
            raise ValueError("collection_ids must be unique")
        return value

    @model_validator(mode="after")
    def validate_sale_price(self) -> "ProductBase":
        if self.sale_price is not None and self.sale_price > self.base_price:
            raise ValueError("sale_price cannot exceed base_price")
        return self


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=2, max_length=180)
    slug: str | None = Field(default=None, min_length=2, max_length=200, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = Field(default=None, min_length=1)
    short_description: str | None = Field(default=None, max_length=500)
    brand: str | None = Field(default=None, min_length=1, max_length=120)
    base_price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    sale_price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    sku: str | None = Field(default=None, min_length=2, max_length=80)
    gender: str | None = Field(default=None, max_length=32)
    is_featured: bool | None = None
    is_active: bool | None = None
    images: list[ProductImageInput] | None = None
    variants: list[ProductVariantInput] | None = None
    collection_ids: list[int] | None = None


class ProductResponse(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    category: CategoryResponse | None = None
    images: list[ProductImageResponse] = []
    variants: list[ProductVariantResponse] = []
    collections: list[CollectionResponse] = []


class ProductPage(BaseModel):
    items: list[ProductResponse]
    total: int
    page: int
    page_size: int
    pages: int
