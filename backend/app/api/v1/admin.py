from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.v1.dependencies import get_db, require_roles
from app.models.catalog import Product, ProductVariant
from app.models.commerce import Order, OrderStatus
from app.models.user import User, UserRole

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)) -> dict[str, object]:
    revenue = db.scalar(select(func.coalesce(func.sum(Order.total_amount), 0)).where(Order.status != OrderStatus.CANCELLED)) or Decimal("0.00")
    return {"success": True, "message": "Dashboard loaded", "data": {"revenue": revenue, "orders": db.scalar(select(func.count(Order.id))) or 0, "customers": db.scalar(select(func.count(User.id)).where(User.role == UserRole.CUSTOMER)) or 0, "products": db.scalar(select(func.count(Product.id)).where(Product.is_active.is_(True))) or 0, "pending_orders": db.scalar(select(func.count(Order.id)).where(Order.status == OrderStatus.PENDING)) or 0, "low_stock_variants": db.scalar(select(func.count(ProductVariant.id)).where(ProductVariant.stock_quantity <= 5, ProductVariant.is_active.is_(True))) or 0}}


@router.get("/orders")
def admin_orders(db: Session = Depends(get_db)) -> dict[str, object]:
    orders = list(db.scalars(select(Order).order_by(Order.created_at.desc()).limit(100)))
    return {"success": True, "message": "Orders loaded", "data": orders}


@router.get("/customers")
def admin_customers(db: Session = Depends(get_db)) -> dict[str, object]:
    customers = list(db.scalars(select(User).where(User.role == UserRole.CUSTOMER).order_by(User.created_at.desc()).limit(100)))
    return {"success": True, "message": "Customers loaded", "data": customers}


@router.get("/products")
def admin_products(db: Session = Depends(get_db)) -> dict[str, object]:
    products = list(db.scalars(select(Product).order_by(Product.created_at.desc()).limit(100)))
    return {"success": True, "message": "Products loaded", "data": products}


@router.get("/inventory")
def admin_inventory(db: Session = Depends(get_db)) -> dict[str, object]:
    variants = list(db.scalars(select(ProductVariant).where(ProductVariant.is_active.is_(True)).order_by(ProductVariant.stock_quantity)))
    return {"success": True, "message": "Inventory loaded", "data": variants}
