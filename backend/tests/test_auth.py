from sqlalchemy.orm import Session

from app.auth.models import User
from app.auth.service import authenticate_user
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
