from decimal import Decimal

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.catalog import Category, Collection, Product, ProductVariant


def _product_options():
    return (
        selectinload(Product.category),
        selectinload(Product.images),
        selectinload(Product.variants),
        selectinload(Product.collections),
    )


def get_category(db: Session, category_id: int) -> Category | None:
    return db.get(Category, category_id)


def list_categories(db: Session, *, include_inactive: bool = False) -> list[Category]:
    query = select(Category).order_by(Category.name)
    if not include_inactive:
        query = query.where(Category.is_active.is_(True))
    return list(db.scalars(query))


def get_collection(db: Session, collection_id: int) -> Collection | None:
    return db.get(Collection, collection_id)


def list_collections(db: Session, *, include_inactive: bool = False) -> list[Collection]:
    query = select(Collection).order_by(Collection.name)
    if not include_inactive:
        query = query.where(Collection.is_active.is_(True))
    return list(db.scalars(query))


def get_product(db: Session, product_id: int, *, include_inactive: bool = False) -> Product | None:
    query = select(Product).options(*_product_options()).where(Product.id == product_id)
    if not include_inactive:
        query = query.where(Product.is_active.is_(True))
    return db.scalar(query)


def list_products(
    db: Session,
    *,
    page: int,
    page_size: int,
    search: str | None = None,
    category_id: int | None = None,
    collection_id: int | None = None,
    gender: str | None = None,
    size: str | None = None,
    color: str | None = None,
    available_only: bool = False,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    sort: str = "newest",
    include_inactive: bool = False,
) -> tuple[list[Product], int]:
    filters = []
    if not include_inactive:
        filters.append(Product.is_active.is_(True))
    if search:
        term = f"%{search.strip()}%"
        filters.append(or_(Product.name.ilike(term), Product.description.ilike(term), Product.sku.ilike(term)))
    if category_id is not None:
        filters.append(Product.category_id == category_id)
    if gender:
        filters.append(Product.gender == gender)
    if min_price is not None:
        filters.append(Product.base_price >= min_price)
    if max_price is not None:
        filters.append(Product.base_price <= max_price)
    if collection_id is not None:
        filters.append(Product.collections.any(Collection.id == collection_id))
    if size or color or available_only:
        variant_filter = []
        if size:
            variant_filter.append(Product.variants.any(ProductVariant.size == size))
        if color:
            variant_filter.append(Product.variants.any(ProductVariant.color == color))
        if available_only:
            variant_filter.append(Product.variants.any(ProductVariant.stock_quantity > 0))
        filters.extend(variant_filter)

    base_query = select(Product).where(*filters)
    total = db.scalar(select(func.count()).select_from(base_query.subquery())) or 0
    sort_columns = {
        "newest": desc(Product.created_at),
        "price_asc": asc(Product.base_price),
        "price_desc": desc(Product.base_price),
        "name": asc(Product.name),
    }
    query = base_query.options(*_product_options()).order_by(sort_columns.get(sort, sort_columns["newest"])).offset((page - 1) * page_size).limit(page_size)
    return list(db.scalars(query).unique()), total
