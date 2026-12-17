"""Create the initial admin account. Safe to run multiple times."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import Role, User
from app.core.config import settings
from app.core.db import SessionLocal
from app.core.security import hash_password


def create_admin(db: Session, email: str, password: str) -> tuple[User, bool]:
    """Return (user, created). created=False if the account already existed."""
    user = db.scalar(select(User).where(User.email == email))
    if user is not None:
        return user, False

    user = User(
        email=email,
        password_hash=hash_password(password),
        role=Role.ADMIN,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user, True


def main() -> None:
    with SessionLocal() as db:
        if not settings.admin_email or not settings.admin_password:
            raise ValueError(
                "Admin email and password must be set in the environment variables."
            )
        user, created = create_admin(db, settings.admin_email, settings.admin_password)
        if created:
            print(f"Created admin account: {user.email}")
        else:
            print(f"Admin account already exists: {user.email}")


if __name__ == "__main__":
    main()
