from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.dependencies import get_db, get_optional_current_user
from app.models.user import User
from app.schemas.cart import CartItemCreate, CartItemUpdate, CartResponse
from app.services.cart import CartError, add_item, clear, get_or_create, remove_item, update_item

router = APIRouter(prefix="/cart", tags=["cart"])


def cart_error(error: CartError) -> HTTPException:
    code = status.HTTP_404_NOT_FOUND if str(error).endswith("not found") else status.HTTP_400_BAD_REQUEST
    return HTTPException(status_code=code, detail=str(error))


def owner(user: User | None, session_id: str | None) -> tuple[int | None, str | None]:
    if user:
        return user.id, None
    return None, session_id


@router.get("", response_model=CartResponse)
def get_cart_route(
    cart_session: str | None = Header(default=None, alias="X-Cart-Session"),
    user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    user_id, session_id = owner(user, cart_session)
    return get_or_create(db, user_id=user_id, session_id=session_id)


@router.post("/items", response_model=CartResponse)
def add_cart_item(
    payload: CartItemCreate,
    cart_session: str | None = Header(default=None, alias="X-Cart-Session"),
    user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    user_id, session_id = owner(user, cart_session)
    try:
        return add_item(db, user_id=user_id, session_id=session_id, payload=payload)
    except CartError as error:
        raise cart_error(error) from error


@router.put("/items/{item_id}", response_model=CartResponse)
def update_cart_item(
    item_id: int,
    payload: CartItemUpdate,
    cart_session: str | None = Header(default=None, alias="X-Cart-Session"),
    user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    user_id, session_id = owner(user, cart_session)
    try:
        return update_item(db, user_id=user_id, session_id=session_id, item_id=item_id, payload=payload)
    except CartError as error:
        raise cart_error(error) from error


@router.delete("/items/{item_id}", response_model=CartResponse)
def delete_cart_item(
    item_id: int,
    cart_session: str | None = Header(default=None, alias="X-Cart-Session"),
    user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    user_id, session_id = owner(user, cart_session)
    try:
        return remove_item(db, user_id=user_id, session_id=session_id, item_id=item_id)
    except CartError as error:
        raise cart_error(error) from error


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart(
    cart_session: str | None = Header(default=None, alias="X-Cart-Session"),
    user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
) -> None:
    user_id, session_id = owner(user, cart_session)
    clear(db, user_id=user_id, session_id=session_id)
