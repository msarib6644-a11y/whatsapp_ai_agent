import pytest
from app.core.constants import (
    ROLE_SUPER_ADMIN,
    ROLE_BUSINESS_ADMIN,
    ROLE_AGENT
)
from app.core.permissions import (
    is_valid_role,
    has_required_role,
    has_valid_tenant_assignment
)
# 1. TEST VALID USER ROLES


@pytest.mark.parametrize(
    "role, expected",
    [
        (ROLE_SUPER_ADMIN, True),
        (ROLE_BUSINESS_ADMIN, True),
        (ROLE_AGENT, True),
        ("invalid_role", False),
        ("", False)
    ]
)
def test_valid_role(role, expected):

    assert is_valid_role(role) == expected
# 2. TEST ROLE-BASED PERMISSIONS


@pytest.mark.parametrize(
    "role, allowed_roles, expected",
    [
        (ROLE_SUPER_ADMIN, (ROLE_SUPER_ADMIN,), True),
        (ROLE_BUSINESS_ADMIN, (ROLE_BUSINESS_ADMIN,), True),
        (ROLE_AGENT, (ROLE_AGENT,), True),
        (ROLE_AGENT, (ROLE_SUPER_ADMIN,), False),
        ("invalid_role", ("invalid_role",), False)
    ]
)
def test_role_permission(role, allowed_roles, expected):
    assert has_required_role(
        role,
        *allowed_roles
    ) == expected
# 3. TEST TENANT ASSIGNMENT


@pytest.mark.parametrize(
    "role, tenant_id, expected",
    [
        (ROLE_SUPER_ADMIN, None, True),
        (ROLE_SUPER_ADMIN, 1, False),
        (ROLE_BUSINESS_ADMIN, 1, True),
        (ROLE_BUSINESS_ADMIN, None, False),
        (ROLE_AGENT, 1, True),
        (ROLE_AGENT, None, False),
        ("invalid_role", 1, False)
    ]
)
def test_tenant_assignment(role, tenant_id, expected):
    assert has_valid_tenant_assignment(
        role,
        tenant_id
    ) == expected
