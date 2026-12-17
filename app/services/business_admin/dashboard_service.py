from sqlalchemy.orm import Session
from app.services.business_admin.profile_service import (
    BusinessProfileService
)
from app.services.business_admin.agent_service import (
    AgentService
)
from app.schemas.business_admin.dashboard import (
    BusinessDashboardResponse
)


class BusinessDashboardService:

    def __init__(self, db: Session):

        self.profile_service = BusinessProfileService(db)
        self.agent_service = AgentService(db)

    # GET BUSINESS DASHBOARD STATISTICS

    def get_dashboard_stats(
        self,
        tenant_id: int
    ) -> BusinessDashboardResponse:
        agents = self.agent_service.get_all_agents(
            tenant_id
        )
        business = self.profile_service.get_my_business(
            tenant_id
        )
        total_agents = len(agents)
        active_agents = sum(
            1 for agent in agents if agent.is_active
        )
        inactive_agents = total_agents - active_agents
        return BusinessDashboardResponse(
            tenant_id=business.tenant_id,
            business_name=business.name,
            total_agents=total_agents,
            active_agents=active_agents,
            inactive_agents=inactive_agents
        )
