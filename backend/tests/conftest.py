from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth.models import Role, User
from app.core.db import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app

TEST_PASSWORD = "secret"


@pytest.fixture
def db() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_session_local = sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )
    session = testing_session_local()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def active_user(db: Session) -> User:
    user = User(email="active@example.com", password_hash=hash_password(TEST_PASSWORD))
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def inactive_user(db: Session) -> User:
    user = User(
        email="inactive@example.com",
        password_hash=hash_password(TEST_PASSWORD),
        is_active=False,
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def header_with_token(active_user: User) -> dict[str, str]:
    token = create_access_token(str(active_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_user(db: Session) -> User:
    user = User(
        email="admin@example.com",
        password_hash=hash_password(TEST_PASSWORD),
        role=Role.ADMIN,
        is_active=True,
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
