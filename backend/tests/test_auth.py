from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.models import User
from app.auth.service import authenticate_user
from app.core.security import decode_access_token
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
