from datetime import timedelta

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.dependencies import require_admin
from app.auth.models import User
from app.auth.service import authenticate_user
from app.core.security import create_access_token, decode_access_token
from tests.conftest import TEST_PASSWORD


def test_authenticate_user_with_valid_credentials_returns_user(
    db: Session, active_user: User
) -> None:
    result = authenticate_user(db, active_user.email, TEST_PASSWORD)

    assert result is not None
    assert result.email == active_user.email


def test_authenticate_user_with_invalid_password_returns_none(
    db: Session, active_user: User
) -> None:
    result = authenticate_user(db, active_user.email, "wrong")

    assert result is None


def test_authenticate_user_with_invalid_email_returns_none(db: Session) -> None:
    result = authenticate_user(db, "nonexistent@example.com", TEST_PASSWORD)

    assert result is None


def test_authenticate_user_with_inactive_user_returns_none(
    db: Session, inactive_user: User
) -> None:
    result = authenticate_user(db, inactive_user.email, TEST_PASSWORD)

    assert result is None


def test_login_with_valid_credentials_returns_access_token(
    client: TestClient, active_user: User
) -> None:
    response = client.post(
        "/auth/login",
        data={"username": active_user.email, "password": TEST_PASSWORD},
    )

    assert response.status_code == 200
    body = response.json()

    assert body["access_token"]
    assert body["token_type"] == "bearer"


def test_login_returns_token_with_user_id_as_subject(
    client: TestClient, active_user: User
) -> None:
    response = client.post(
        "/auth/login",
        data={"username": active_user.email, "password": TEST_PASSWORD},
    )

    assert decode_access_token(response.json()["access_token"]) == str(active_user.id)


def test_login_with_wrong_password_returns_401(
    client: TestClient, active_user: User
) -> None:
    response = client.post(
        "/auth/login",
        data={"username": active_user.email, "password": "wrong"},
    )

    assert response.status_code == 401


def test_login_with_unknown_email_returns_401(client: TestClient) -> None:
    response = client.post(
        "/auth/login",
        data={"username": "nonexistent@example.com", "password": TEST_PASSWORD},
    )

    assert response.status_code == 401


def test_login_with_inactive_user_returns_401(
    client: TestClient, inactive_user: User
) -> None:
    response = client.post(
        "/auth/login",
        data={"username": inactive_user.email, "password": TEST_PASSWORD},
    )

    assert response.status_code == 401


def test_login_without_password_returns_422(
    client: TestClient, active_user: User
) -> None:
    response = client.post(
        "/auth/login",
        data={"username": active_user.email},
    )

    assert response.status_code == 422


def test_read_me_with_valid_token_returns_current_user(
    client: TestClient, active_user: User, header_with_token: dict[str, str]
) -> None:
    response = client.get("/auth/me", headers=header_with_token)

    assert response.status_code == 200
    body = response.json()

    assert body["id"] == active_user.id
    assert body["email"] == active_user.email
    assert "password_hash" not in body


def test_read_me_without_token_returns_401(client: TestClient) -> None:
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_read_me_with_invalid_token_returns_401(client: TestClient) -> None:
    response = client.get("/auth/me", headers={"Authorization": "Bearer invalid_token"})

    assert response.status_code == 401


def test_read_me_with_expired_token_returns_401(
    client: TestClient, active_user: User
) -> None:
    # Create an expired token by setting a negative expiration time
    expired_token = create_access_token(
        str(active_user.id), expires_delta=timedelta(minutes=-1)
    )

    response = client.get(
        "/auth/me", headers={"Authorization": f"Bearer {expired_token}"}
    )

    assert response.status_code == 401


def test_read_me_with_deactivated_user_returns_401(
    client: TestClient,
    db: Session,
    active_user: User,
    header_with_token: dict[str, str],
) -> None:
    active_user.is_active = False
    db.commit()

    response = client.get("/auth/me", headers=header_with_token)

    assert response.status_code == 401


def test_read_me_with_token_of_nonexistent_user_returns_401(client: TestClient) -> None:
    # Create a token for a user ID that does not exist
    nonexistent_user_id = 9999
    token = create_access_token(str(nonexistent_user_id))
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401


def test_read_me_with_non_numeric_subject_returns_401(client: TestClient) -> None:
    # Create a token with a non-numeric subject
    token = create_access_token("abc")
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401


def test_require_admin_with_regular_user_raises_403(
    active_user: User,
) -> None:
    with pytest.raises(HTTPException) as exc_info:
        require_admin(active_user)

    assert exc_info.value.status_code == 403


def test_require_admin_with_admin_user_returns_user(
    admin_user: User,
) -> None:
    result = require_admin(admin_user)

    assert result == admin_user
