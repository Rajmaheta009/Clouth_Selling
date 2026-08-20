from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, LogoutRequest, PasswordChangeRequest, ProfileUpdateRequest, RefreshRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.auth import AuthError, change_password, login, logout, refresh, register, update_profile

router = APIRouter(prefix="/auth", tags=["authentication"])


def _auth_error(error: AuthError) -> HTTPException:
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error))


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        return register(db, payload)
    except AuthError as error:
        raise _auth_error(error) from error


@router.post("/login", response_model=TokenResponse)
def login_user(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        return login(db, payload)
    except AuthError as error:
        raise _auth_error(error) from error


@router.post("/refresh", response_model=TokenResponse)
def refresh_access_token(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        return refresh(db, payload.refresh_token)
    except AuthError as error:
        raise _auth_error(error) from error


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_user(payload: LogoutRequest, db: Session = Depends(get_db)) -> None:
    logout(db, payload.refresh_token)


@router.get("/me", response_model=UserResponse)
def current_user(user: User = Depends(get_current_user)) -> User:
    return user


@router.put("/profile", response_model=UserResponse)
def update_user_profile(payload: ProfileUpdateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> User:
    return update_profile(db, user, payload.name, payload.phone)


@router.put("/password", status_code=status.HTTP_200_OK)
def update_user_password(payload: PasswordChangeRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        change_password(db, user, payload.current_password, payload.new_password)
        return {"message": "Password updated successfully"}
    except AuthError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
