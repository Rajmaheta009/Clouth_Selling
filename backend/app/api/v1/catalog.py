from decimal import Decimal
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.v1.dependencies import get_db, require_roles
from app.models.user import User, UserRole
from app.schemas.catalog import (
    CategoryCreate, CategoryResponse, CategoryUpdate, CollectionCreate, CollectionResponse, CollectionUpdate,
    ProductCreate, ProductPage, ProductResponse, ProductUpdate,
)
from app.repositories.catalog import get_category, get_collection, get_product, list_categories, list_collections, list_products
from app.services.catalog import (
    CatalogError, create_category, create_collection, create_product, delete_category, delete_collection,
    delete_product, update_category, update_collection, update_product,
)

router = APIRouter(tags=["catalog"])
admin_user = Depends(require_roles(UserRole.ADMIN))


def catalog_error(error: CatalogError) -> HTTPException:
    status_code = status.HTTP_404_NOT_FOUND if str(error).endswith("not found") else status.HTTP_400_BAD_REQUEST
    return HTTPException(status_code=status_code, detail=str(error))


@router.get("/products", response_model=ProductPage)
def products(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    search: str | None = None,
    category_id: int | None = Query(default=None, gt=0),
    collection_id: int | None = Query(default=None, gt=0),
    gender: str | None = None,
    size: str | None = None,
    color: str | None = None,
    available_only: bool = False,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    sort: str = Query(default="newest", pattern="^(newest|price_asc|price_desc|name)$"),
    db: Session = Depends(get_db),
) -> ProductPage:
    items, total = list_products(db, page=page, page_size=page_size, search=search, category_id=category_id, collection_id=collection_id, gender=gender, size=size, color=color, available_only=available_only, min_price=min_price, max_price=max_price, sort=sort)
    return ProductPage(items=items, total=total, page=page, page_size=page_size, pages=ceil(total / page_size) if total else 0)


@router.get("/products/{product_id}", response_model=ProductResponse)
def product(product_id: int, db: Session = Depends(get_db)) -> ProductResponse:
    result = get_product(db, product_id)
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")
    return result


@router.post("/products", response_model=ProductResponse, status_code=201, dependencies=[admin_user])
def create_product_route(payload: ProductCreate, db: Session = Depends(get_db)) -> ProductResponse:
    try:
        return create_product(db, payload)
    except CatalogError as error:
        raise catalog_error(error) from error


@router.put("/products/{product_id}", response_model=ProductResponse, dependencies=[admin_user])
def update_product_route(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)) -> ProductResponse:
    try:
        return update_product(db, product_id, payload)
    except CatalogError as error:
        raise catalog_error(error) from error


@router.delete("/products/{product_id}", status_code=204, dependencies=[admin_user])
def delete_product_route(product_id: int, db: Session = Depends(get_db)) -> None:
    try:
        delete_product(db, product_id)
    except CatalogError as error:
        raise catalog_error(error) from error


@router.get("/categories", response_model=list[CategoryResponse])
def categories(db: Session = Depends(get_db)) -> list[CategoryResponse]:
    return list_categories(db)


@router.get("/categories/{category_id}", response_model=CategoryResponse)
def category(category_id: int, db: Session = Depends(get_db)) -> CategoryResponse:
    result = get_category(db, category_id)
    if not result:
        raise HTTPException(status_code=404, detail="Category not found")
    return result


@router.post("/categories", response_model=CategoryResponse, status_code=201, dependencies=[admin_user])
def create_category_route(payload: CategoryCreate, db: Session = Depends(get_db)) -> CategoryResponse:
    try:
        return create_category(db, payload)
    except CatalogError as error:
        raise catalog_error(error) from error


@router.put("/categories/{category_id}", response_model=CategoryResponse, dependencies=[admin_user])
def update_category_route(category_id: int, payload: CategoryUpdate, db: Session = Depends(get_db)) -> CategoryResponse:
    try:
        return update_category(db, category_id, payload)
    except CatalogError as error:
        raise catalog_error(error) from error


@router.delete("/categories/{category_id}", status_code=204, dependencies=[admin_user])
def delete_category_route(category_id: int, db: Session = Depends(get_db)) -> None:
    try:
        delete_category(db, category_id)
    except CatalogError as error:
        raise catalog_error(error) from error


@router.get("/collections", response_model=list[CollectionResponse])
def collections(db: Session = Depends(get_db)) -> list[CollectionResponse]:
    return list_collections(db)


@router.get("/collections/{collection_id}", response_model=CollectionResponse)
def collection(collection_id: int, db: Session = Depends(get_db)) -> CollectionResponse:
    result = get_collection(db, collection_id)
    if not result:
        raise HTTPException(status_code=404, detail="Collection not found")
    return result


@router.post("/collections", response_model=CollectionResponse, status_code=201, dependencies=[admin_user])
def create_collection_route(payload: CollectionCreate, db: Session = Depends(get_db)) -> CollectionResponse:
    try:
        return create_collection(db, payload)
    except CatalogError as error:
        raise catalog_error(error) from error


@router.put("/collections/{collection_id}", response_model=CollectionResponse, dependencies=[admin_user])
def update_collection_route(collection_id: int, payload: CollectionUpdate, db: Session = Depends(get_db)) -> CollectionResponse:
    try:
        return update_collection(db, collection_id, payload)
    except CatalogError as error:
        raise catalog_error(error) from error


@router.delete("/collections/{collection_id}", status_code=204, dependencies=[admin_user])
def delete_collection_route(collection_id: int, db: Session = Depends(get_db)) -> None:
    try:
        delete_collection(db, collection_id)
    except CatalogError as error:
        raise catalog_error(error) from error
