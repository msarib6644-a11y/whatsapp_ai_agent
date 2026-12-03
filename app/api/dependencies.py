import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.models.tenant import Tenant
from app.core.config import settings
from app.core.constants import TENANT_ROLES
from app.core.permissions import (
    is_valid_role,
    has_required_role,
    has_valid_tenant_assignment
)


bearer_scheme = HTTPBearer()

# 1. GET CURRENT AUTHENTICATED USER


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
) -> User:
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    # Decode and validate JWT token
    try:

        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception

        user_id = int(user_id)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    # Retrieve user from database
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    # Validate user existence and account status
    if user is None or not user.is_active:
        raise credentials_exception

    # Validate user role
    if not is_valid_role(user.role):
        raise credentials_exception

    # Validate role and tenant assignment
    if not has_valid_tenant_assignment(
        user.role,
        user.tenant_id
    ):
        raise credentials_exception
    # Verify tenant existence and status
    # Only Business Admins and Support Agents
    if user.role in TENANT_ROLES:

        tenant = db.query(Tenant).filter(
            Tenant.id == user.tenant_id
        ).first()

        if tenant is None or not tenant.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Business account is inactive"
            )

    return user
# 2. ROLE-BASED ACCESS CONTROL (RBAC)


def require_roles(*allowed_roles: str):
    def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:

        if not has_required_role(
            current_user.role,
            *allowed_roles
        ):

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action"
            )
        return current_user
    return role_checker
