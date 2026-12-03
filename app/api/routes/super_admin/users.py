from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.core.constants import ROLE_SUPER_ADMIN
from app.api.dependencies import require_roles
from app.schemas.super_admin.user import CreateBusinessAdminRequest
from app.schemas.user import UserResponse, UpdateUserStatusRequest
from app.services.super_admin.user_service import UserService


router = APIRouter(
    prefix="/super-admin",
    tags=["Super Admin - Users"]
)


# Get all platform users
@router.get(
    "/users",
    response_model=list[UserResponse]
)
def get_all_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_SUPER_ADMIN)
    )
):
    service = UserService(db)
    return service.get_all_users()


# Activate or deactivate a user
@router.patch(
    "/users/{user_id}/status",
    response_model=UserResponse
)
def update_user_status(
    user_id: int,
    data: UpdateUserStatusRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_SUPER_ADMIN)
    )
):
    service = UserService(db)
    return service.update_user_status(
        user_id,
        data,
        current_user
    )


# Create a Business Admin for a tenant
@router.post(
    "/tenants/{tenant_id}/admins",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_business_admin(
    tenant_id: int,
    data: CreateBusinessAdminRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_SUPER_ADMIN)
    )
):
    service = UserService(db)
    return service.create_business_admin(
        tenant_id,
        data
    )
