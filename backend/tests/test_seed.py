from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.models import Role, User
from app.core.security import verify_password
from scripts.seed import create_admin


def test_created_admin_user_has_correct_role_and_is_active_and_has_correct_password(
    db: Session,
) -> None:
    user, created = create_admin(db, "admin@example.com", "secret")

    assert created is True
    assert verify_password("secret", user.password_hash)
    assert user.role == Role.ADMIN
    assert user.is_active is True


def test_create_admin_returns_existing_user_if_already_exists(db: Session) -> None:
    # Create the admin user for the first time
    create_admin(db, "admin@example.com", "secret")

    # Try to create the admin user again
    _, created2 = create_admin(db, "admin@example.com", "secret")

    count = db.scalar(select(func.count()).select_from(User))

    assert created2 is False
    assert count == 1
