from collections.abc import Generator

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.api.v1.dependencies import require_roles
from app.main import app
from app.models.user import User, UserRole


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)

    def override_get_db() -> Generator[Session, None, None]:
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_register_login_me_refresh_and_logout(client: TestClient) -> None:
    registration = client.post(
        "/api/v1/auth/register",
        json={"name": "Asha Rao", "email": "asha@example.com", "password": "correct horse battery staple"},
    )
    assert registration.status_code == 201
    tokens = registration.json()
    assert tokens["user"]["role"] == "customer"
    assert tokens["access_token"] and tokens["refresh_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "asha@example.com"

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "ASHA@example.com", "password": "correct horse battery staple"},
    )
    assert login.status_code == 200

    refreshed = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert refreshed.status_code == 200
    assert refreshed.json()["refresh_token"] != tokens["refresh_token"]

    logout = client.post("/api/v1/auth/logout", json={"refresh_token": refreshed.json()["refresh_token"]})
    assert logout.status_code == 204
    revoked = client.post("/api/v1/auth/refresh", json={"refresh_token": refreshed.json()["refresh_token"]})
    assert revoked.status_code == 401


def test_invalid_login_and_duplicate_registration_are_generic(client: TestClient) -> None:
    payload = {"name": "Asha Rao", "email": "asha@example.com", "password": "correct horse battery staple"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    duplicate = client.post("/api/v1/auth/register", json=payload)
    assert duplicate.status_code == 401
    assert duplicate.json()["detail"] == "Unable to register with those credentials"

    invalid_login = client.post(
        "/api/v1/auth/login",
        json={"email": payload["email"], "password": "wrong password"},
    )
    assert invalid_login.status_code == 401
    assert invalid_login.json()["detail"] == "Invalid email or password"


def test_invalid_access_token_is_rejected(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert response.status_code == 401


def test_role_guard_rejects_non_admin_users() -> None:
    admin_guard = require_roles(UserRole.ADMIN)
    assert admin_guard(User(role=UserRole.ADMIN))
    with pytest.raises(HTTPException) as error:
        admin_guard(User(role=UserRole.CUSTOMER))
    assert error.value.status_code == 403


def test_profile_and_password_update(client: TestClient) -> None:
    registration = client.post(
        "/api/v1/auth/register",
        json={"name": "Asha Rao", "email": "asha@example.com", "password": "correct horse battery staple"},
    )
    tokens = registration.json()
    auth_header = {"Authorization": f"Bearer {tokens['access_token']}"}

    update_res = client.put("/api/v1/auth/profile", headers=auth_header, json={"name": "Asha K. Rao", "phone": "+91 99999 88888"})
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "Asha K. Rao"
    assert update_res.json()["phone"] == "+91 99999 88888"

    pw_res = client.put("/api/v1/auth/password", headers=auth_header, json={"current_password": "correct horse battery staple", "new_password": "new secure password 123"})
    assert pw_res.status_code == 200

    login_new = client.post("/api/v1/auth/login", json={"email": "asha@example.com", "password": "new secure password 123"})
    assert login_new.status_code == 200