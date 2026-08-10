from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.catalog import Category, Collection, Product, ProductImage, ProductVariant
from app.repositories.catalog import get_category, get_collection, get_product, list_categories, list_collections, list_products
from app.schemas.catalog import CategoryCreate, CategoryUpdate, CollectionCreate, CollectionUpdate, ProductCreate, ProductUpdate


class CatalogError(Exception):
    pass


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise CatalogError("Catalog data conflicts with an existing record") from exc


def create_category(db: Session, payload: CategoryCreate) -> Category:
    if payload.parent_id is not None and not get_category(db, payload.parent_id):
        raise CatalogError("Parent category not found")
    category = Category(**payload.model_dump())
    db.add(category)
    _commit(db)
    db.refresh(category)
    return category


def update_category(db: Session, category_id: int, payload: CategoryUpdate) -> Category:
    category = get_category(db, category_id)
    if not category:
        raise CatalogError("Category not found")
    if payload.parent_id == category_id:
        raise CatalogError("A category cannot be its own parent")
    if payload.parent_id is not None and not get_category(db, payload.parent_id):
        raise CatalogError("Parent category not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(category, key, value)
    _commit(db)
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> None:
    category = get_category(db, category_id)
    if not category:
        raise CatalogError("Category not found")
    category.is_active = False
    _commit(db)


def create_collection(db: Session, payload: CollectionCreate) -> Collection:
    collection = Collection(**payload.model_dump())
    db.add(collection)
    _commit(db)
    db.refresh(collection)
    return collection


def update_collection(db: Session, collection_id: int, payload: CollectionUpdate) -> Collection:
    collection = get_collection(db, collection_id)
    if not collection:
        raise CatalogError("Collection not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(collection, key, value)
    _commit(db)
    db.refresh(collection)
    return collection


def delete_collection(db: Session, collection_id: int) -> None:
    collection = get_collection(db, collection_id)
    if not collection:
        raise CatalogError("Collection not found")
    collection.is_active = False
    _commit(db)


def _validate_product_relations(db: Session, category_id: int | None, collection_ids: list[int]) -> list[Collection]:
    if category_id is not None and not get_category(db, category_id):
        raise CatalogError("Category not found")
    collections = [get_collection(db, collection_id) for collection_id in collection_ids]
    if any(collection is None for collection in collections):
        raise CatalogError("Collection not found")
    return [collection for collection in collections if collection is not None]


def create_product(db: Session, payload: ProductCreate) -> Product:
    collections = _validate_product_relations(db, payload.category_id, payload.collection_ids)
    values = payload.model_dump(exclude={"images", "variants", "collection_ids"})
    product = Product(**values, collections=collections)
    product.images = [ProductImage(**image.model_dump()) for image in payload.images]
    product.variants = [ProductVariant(**variant.model_dump()) for variant in payload.variants]
    db.add(product)
    _commit(db)
    return get_product(db, product.id, include_inactive=True)  # type: ignore[return-value]


def update_product(db: Session, product_id: int, payload: ProductUpdate) -> Product:
    product = get_product(db, product_id, include_inactive=True)
    if not product:
        raise CatalogError("Product not found")
    values = payload.model_dump(exclude_unset=True)
    collection_ids = values.pop("collection_ids", None)
    images = values.pop("images", None)
    variants = values.pop("variants", None)
    if "category_id" in values or collection_ids is not None:
        collections = _validate_product_relations(db, values.get("category_id", product.category_id), collection_ids or [])
        if collection_ids is not None:
            product.collections = collections
    for key, value in values.items():
        setattr(product, key, value)
    if images is not None:
        product.images = [ProductImage(**image.model_dump()) for image in images]
    if variants is not None:
        product.variants = [ProductVariant(**variant.model_dump()) for variant in variants]
    _commit(db)
    return get_product(db, product.id, include_inactive=True)  # type: ignore[return-value]


def delete_product(db: Session, product_id: int) -> None:
    product = get_product(db, product_id, include_inactive=True)
    if not product:
        raise CatalogError("Product not found")
    product.is_active = False
    _commit(db)
