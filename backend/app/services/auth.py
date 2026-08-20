from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.models.user import RefreshToken, User, UserRole
from app.repositories.user import create_user, get_user_by_email, get_user_by_id
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse


class AuthError(Exception):
    """Expected authentication failure safe to show to API clients."""


def _issue_tokens(db: Session, user: User) -> TokenResponse:
    refresh_token, expires_at = create_refresh_token()
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=expires_at,
        )
    )
    db.commit()
    db.refresh(user)
    return TokenResponse(
        access_token=create_access_token(user_id=user.id, role=user.role.value),
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user),
    )


def register(db: Session, payload: RegisterRequest) -> TokenResponse:
    if get_user_by_email(db, str(payload.email)):
        raise AuthError("Unable to register with those credentials")
    try:
        user = create_user(
            db,
            name=payload.name,
            email=str(payload.email),
            phone=payload.phone,
            password_hash=hash_password(payload.password),
        )
        return _issue_tokens(db, user)
    except IntegrityError as exc:
        db.rollback()
        raise AuthError("Unable to register with those credentials") from exc


def login(db: Session, payload: LoginRequest) -> TokenResponse:
    user = get_user_by_email(db, str(payload.email))
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise AuthError("Invalid email or password")
    return _issue_tokens(db, user)


def refresh(db: Session, raw_refresh_token: str) -> TokenResponse:
    token_hash = hash_refresh_token(raw_refresh_token)
    stored = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    now = datetime.now(UTC)
    expires_at = stored.expires_at.replace(tzinfo=UTC) if stored and stored.expires_at.tzinfo is None else stored.expires_at if stored else None
    if not stored or stored.revoked_at or expires_at <= now:
        raise AuthError("Invalid or expired refresh token")
    user = get_user_by_id(db, stored.user_id)
    if not user or not user.is_active:
        raise AuthError("Invalid or expired refresh token")
    stored.revoked_at = now
    return _issue_tokens(db, user)


def logout(db: Session, raw_refresh_token: str) -> None:
    stored = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == hash_refresh_token(raw_refresh_token)))
    if stored and not stored.revoked_at:
        stored.revoked_at = datetime.now(UTC)
        db.commit()


def update_profile(db: Session, user: User, name: str, phone: str | None) -> User:
    user.name = name
    user.phone = phone
    db.commit()
    db.refresh(user)
    return user


def change_password(db: Session, user: User, current_password: str, new_password: str) -> None:
    if not verify_password(current_password, user.password_hash):
        raise AuthError("Current password is incorrect")
    user.password_hash = hash_password(new_password)
    db.commit()
