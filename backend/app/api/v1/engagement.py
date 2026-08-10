from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.engagement import ContactCreate, ReviewCreate, ReviewResponse, WishlistResponse
from app.services.engagement import EngagementError, add_review, add_wishlist, create_contact, list_reviews, list_wishlist, remove_wishlist

router = APIRouter(tags=["engagement"])


@router.get("/wishlist", response_model=list[WishlistResponse])
def wishlist(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[WishlistResponse]:
    return list_wishlist(db, user.id)


@router.post("/wishlist/{product_id}", response_model=WishlistResponse)
def wishlist_add(product_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> WishlistResponse:
    try:
        return add_wishlist(db, user.id, product_id)
    except EngagementError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.delete("/wishlist/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def wishlist_remove(product_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> None:
    remove_wishlist(db, user.id, product_id)


@router.get("/products/{product_id}/reviews", response_model=list[ReviewResponse])
def reviews(product_id: int, db: Session = Depends(get_db)) -> list[ReviewResponse]:
    return list_reviews(db, product_id)


@router.post("/products/{product_id}/reviews", response_model=ReviewResponse, status_code=201)
def review(product_id: int, payload: ReviewCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ReviewResponse:
    try:
        return add_review(db, user, product_id, payload)
    except EngagementError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.post("/contact", status_code=201)
def contact(payload: ContactCreate, db: Session = Depends(get_db)) -> dict[str, object]:
    create_contact(db, payload)
    return {"success": True, "message": "Message received", "data": None}