from sqlalchemy.orm import Session
from app.services.super_admin.tenant_service import TenantService
from app.services.super_admin.user_service import UserService
from app.schemas.super_admin.dashboard import DashboardResponse


class DashboardService:
    def __init__(self, db: Session):
        self.tenant_service = TenantService(db)
        self.user_service = UserService(db)

    def get_dashboard_stats(self) -> DashboardResponse:
        tenants = self.tenant_service.get_all_tenants()
        users = self.user_service.get_all_users()

        total_tenants = len(tenants)
        active_tenants = sum(
            1 for tenant in tenants if tenant.is_active
        )
        inactive_tenants = total_tenants - active_tenants
        total_users = len(users)
        active_users = sum(
            1 for user in users if user.is_active
        )
        inactive_users = total_users - active_users
        return DashboardResponse(
            total_tenants=total_tenants,
            active_tenants=active_tenants,
            inactive_tenants=inactive_tenants,
            total_users=total_users,
            active_users=active_users,
            inactive_users=inactive_users
        )
    