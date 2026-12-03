from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.core.constants import ROLE_SUPER_ADMIN
from app.api.dependencies import require_roles
from app.schemas.super_admin.dashboard import DashboardResponse
from app.services.super_admin.dashboard_service import DashboardService

router = APIRouter(
    prefix="/super-admin/dashboard",
    tags=["Super Admin - Dashboard"]
)


@router.get(
    "",
    response_model=DashboardResponse
)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_SUPER_ADMIN)
    )
):
    service = DashboardService(db)
    return service.get_dashboard_stats()
