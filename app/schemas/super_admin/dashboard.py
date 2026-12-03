from pydantic import BaseModel


class DashboardResponse(BaseModel):
    total_tenants: int
    active_tenants: int
    inactive_tenants: int
    total_users: int
    active_users: int
    inactive_users: int
