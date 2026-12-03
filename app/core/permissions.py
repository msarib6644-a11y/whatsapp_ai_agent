from app.core.constants import (
    ROLE_SUPER_ADMIN,
    VALID_ROLES,
    TENANT_ROLES
)

# 1. VALIDATE USER ROLE


def is_valid_role(role: str) -> bool:

    return role in VALID_ROLES

# 2. VALIDATE ROLE PERMISSION


def has_required_role(
    role: str,
    *allowed_roles: str
) -> bool:

    return (
        is_valid_role(role)
        and role in allowed_roles
    )

# 3. VALIDATE TENANT ASSIGNMENT


def has_valid_tenant_assignment(
    role: str,
    tenant_id: int | None
) -> bool:

    if role == ROLE_SUPER_ADMIN:
        return tenant_id is None

    if role in TENANT_ROLES:
        return tenant_id is not None

    return False
