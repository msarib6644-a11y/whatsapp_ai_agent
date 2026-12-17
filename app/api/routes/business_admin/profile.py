from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.core.constants import ROLE_BUSINESS_ADMIN
from app.api.dependencies import require_roles

from app.schemas.business import (
    BusinessResponse,
    BusinessUpdateRequest
)
from app.services.business_admin.profile_service import (
    BusinessProfileService
)

router = APIRouter(
    prefix="/business-admin/profile",
    tags=["Business Admin - Profile"]
)


# 1. GET BUSINESS PROFILE

@router.get(
    "",
    response_model=BusinessResponse
)
def get_my_business(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):
    service = BusinessProfileService(db)
    return service.get_my_business(
        tenant_id=current_user.tenant_id
    )


# 2. UPDATE BUSINESS PROFILE

@router.patch(
    "",
    response_model=BusinessResponse
)
def update_my_business(
    data: BusinessUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):
    service = BusinessProfileService(db)
    return service.update_my_business(
        tenant_id=current_user.tenant_id,
        data=data
    )
