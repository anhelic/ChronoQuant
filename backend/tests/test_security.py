from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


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


def test_create_and_decode_access_token() -> None:
    subject = "test_subject"

    token = create_access_token(subject)

    decoded_subject = decode_access_token(token)

    assert decoded_subject == subject


def test_expired_access_token_raises_exception() -> None:
    subject = "test_subject"
    # Token already expired
    token = create_access_token(subject, expires_delta=timedelta(minutes=-1))

    with pytest.raises(ValueError):
        decode_access_token(token)


def test_forged_access_token_raises_exception() -> None:
    subject = "test_subject"
    token = create_access_token(subject)
    # Forge the token by modifying the last character
    forged_token = token[:-1] + ("a" if token[-1] != "a" else "b")

    with pytest.raises(ValueError):
        decode_access_token(forged_token)


def test_access_token_signed_with_wrong_secret_key_raises_exception() -> None:
    payload = {
        "sub": "test_subject",
        "exp": datetime.now(UTC) + timedelta(minutes=1),
    }
    token = jwt.encode(
        payload, "wrong-secret-key-that-is-long-enough", algorithm="HS256"
    )

    with pytest.raises(ValueError):
        decode_access_token(token)
