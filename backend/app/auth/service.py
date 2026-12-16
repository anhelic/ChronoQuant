from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.security import hash_password, verify_password

DUMMY_HASH = hash_password("dummy")


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        verify_password(password, DUMMY_HASH)  # Prevent timing attacks
        return None
    if not verify_password(password, user.password_hash):
        return None
    if not user.is_active:
        return None
    return user
