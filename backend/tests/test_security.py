import pytest

from app.core.security import hash_password, verify_password


def test_hash_password_returns_bcrypt_hash() -> None:
    hashed = hash_password("secret")

    assert hashed != "secret"
    assert hashed.startswith("$2b$")


def test_verify_password_accepts_correct_password() -> None:
    password = "secret"
    hashed = hash_password(password)
    is_valid = verify_password(password, hashed)

    assert is_valid is True


def test_verify_password_rejects_wrong_password() -> None:
    password = "secret"
    hashed = hash_password(password)
    is_valid = verify_password("wrong", hashed)

    assert is_valid is False


def test_hash_password_uses_random_salt() -> None:
    password = "secret"
    hashed1 = hash_password(password)
    hashed2 = hash_password(password)

    assert hashed1 != hashed2


def test_hash_password_rejects_password_longer_than_72_bytes() -> None:
    long_password = "a" * 73

    with pytest.raises(ValueError):
        hash_password(long_password)
