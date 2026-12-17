from pydantic import BaseModel


class BusinessDashboardResponse(BaseModel):

    tenant_id: int
    business_name: str
    total_agents: int
    active_agents: int
    inactive_agents: int
