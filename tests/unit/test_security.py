from datetime import datetime, timezone
import jwt
import pytest
from app.core.config import settings
from app.core.constants import (
    ROLE_SUPER_ADMIN,
    ROLE_BUSINESS_ADMIN,
    ROLE_AGENT
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)
# TEST 1: PASSWORD HASHING


def test_password_hashing():
    password = "TestPassword123!"
    hashed_password = hash_password(password)
    assert hashed_password != password
    assert verify_password(
        password,
        hashed_password
    ) is True
# TEST 2: REJECT INCORRECT PASSWORD


def test_incorrect_password():
    hashed_password = hash_password(
        "TestPassword123!"
    )
    assert verify_password(
        "WrongPassword123!",
        hashed_password
    ) is False
# TEST 3: UNIQUELY SALTED PASSWORD HASHES


def test_unique_password_hashes():
    password = "TestPassword123!"
    first_hash = hash_password(password)
    second_hash = hash_password(password)
    assert first_hash != second_hash
    assert verify_password(password, first_hash)
    assert verify_password(password, second_hash)
# TEST 4: JWT ACCESS TOKEN GENERATION


@pytest.mark.parametrize(
    "role, tenant_id",
    [
        (ROLE_SUPER_ADMIN, None),
        (ROLE_BUSINESS_ADMIN, 1),
        (ROLE_AGENT, 1)
    ]
)
def test_create_access_token(role, tenant_id):
    token = create_access_token(
        user_id=10,
        role=role,
        tenant_id=tenant_id
    )
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    assert payload["sub"] == "10"
    assert payload["role"] == role
    assert payload["tenant_id"] == tenant_id
    assert payload["iat"] <= int(
        datetime.now(timezone.utc).timestamp()
    )
    assert payload["exp"] - payload["iat"] == (
        settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
# TEST 5: REJECT INVALID JWT SIGNATURE


def test_invalid_token_signature():
    token = create_access_token(
        user_id=10,
        role=ROLE_BUSINESS_ADMIN,
        tenant_id=1
    )
    with pytest.raises(jwt.InvalidSignatureError):
        jwt.decode(
            token,
            "incorrect-test-secret-key-12345678901234567890",
            algorithms=[settings.JWT_ALGORITHM]
        )
# TEST 6: REJECT EXPIRED JWT


def test_expired_access_token(monkeypatch):
    monkeypatch.setattr(
        settings,
        "ACCESS_TOKEN_EXPIRE_MINUTES",
        -1
    )
    token = create_access_token(
        user_id=10,
        role=ROLE_BUSINESS_ADMIN,
        tenant_id=1
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
