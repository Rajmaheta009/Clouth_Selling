from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.v1.dependencies import get_current_user, get_db, require_roles
from app.models.user import User, UserRole
from app.schemas.orders import CouponValidateRequest, CouponValidateResponse, OrderCreate, OrderResponse, OrderStatusUpdate
from app.services.orders import OrderError, create_order, get_order, list_orders, validate_coupon

router = APIRouter(tags=["orders"])


@router.post("/orders", response_model=OrderResponse, status_code=201)
def create_order_route(payload: OrderCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> OrderResponse:
    try:
        return create_order(db, user, payload)
    except OrderError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/orders", response_model=list[OrderResponse])
def orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[OrderResponse]:
    return list_orders(db, user.id)


@router.get("/orders/{order_id}", response_model=OrderResponse)
def order(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> OrderResponse:
    result = get_order(db, order_id, user.id)
    if not result:
        raise HTTPException(status_code=404, detail="Order not found")
    return result


@router.put("/orders/{order_id}/status", response_model=OrderResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def update_order_status(order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db)) -> OrderResponse:
    result = get_order(db, order_id)
    if not result:
        raise HTTPException(status_code=404, detail="Order not found")
    result.status = payload.status
    db.commit()
    db.refresh(result)
    return result


@router.post("/coupons/validate", response_model=CouponValidateResponse)
def coupon(payload: CouponValidateRequest, db: Session = Depends(get_db)) -> CouponValidateResponse:
    return validate_coupon(db, payload.code, payload.subtotal)