from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.core.constants import ROLE_BUSINESS_ADMIN
from app.api.dependencies import require_roles
from app.schemas.business_admin.dashboard import (
    BusinessDashboardResponse
)
from app.services.business_admin.dashboard_service import (
    BusinessDashboardService
)

router = APIRouter(
    prefix="/business-admin/dashboard",
    tags=["Business Admin - Dashboard"]
)


# GET BUSINESS DASHBOARD STATISTICS

@router.get(
    "",
    response_model=BusinessDashboardResponse
)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):
    service = BusinessDashboardService(db)
    return service.get_dashboard_stats(
        tenant_id=current_user.tenant_id
    )
