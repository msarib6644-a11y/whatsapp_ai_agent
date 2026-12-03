from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.core.constants import ROLE_SUPER_ADMIN
from app.api.dependencies import require_roles
from app.schemas.super_admin.tenant import (
    TenantCreateRequest,
    TenantStatusUpdate,
    TenantResponse
)
from app.services.super_admin.tenant_service import (
    TenantService
)
# SUPER ADMIN TENANT ROUTER

router = APIRouter(
    prefix="/super-admin/tenants",
    tags=["Super Admin - Tenants"]
)
# 1. CREATE TENANT


@router.post(
    "",
    response_model=TenantResponse,
    status_code=status.HTTP_201_CREATED
)
def create_tenant(
    data: TenantCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_SUPER_ADMIN)
    )
):
    service = TenantService(db)
    return service.create_tenant(data)
# 2. GET ALL TENANTS


@router.get(
    "",
    response_model=list[TenantResponse]
)
def get_all_tenants(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_SUPER_ADMIN)
    )
):
    service = TenantService(db)

    return service.get_all_tenants()
# 3. GET TENANT BY ID


@router.get(
    "/{tenant_id}",
    response_model=TenantResponse
)
def get_tenant_by_id(
    tenant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_SUPER_ADMIN)
    )
):
    service = TenantService(db)
    return service.get_tenant_by_id(tenant_id)
# 4. UPDATE TENANT STATUS


@router.patch(
    "/{tenant_id}/status",
    response_model=TenantResponse
)
def update_tenant_status(
    tenant_id: int,
    data: TenantStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_SUPER_ADMIN)
    )
):
    service = TenantService(db)
    return service.update_tenant_status(
        tenant_id=tenant_id,
        data=data
    )
