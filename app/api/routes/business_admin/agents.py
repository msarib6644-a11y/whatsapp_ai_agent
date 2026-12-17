from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.core.constants import ROLE_BUSINESS_ADMIN
from app.api.dependencies import require_roles
from app.schemas.user import (
    UserResponse,
    CreateAgentRequest,
    UpdateUserStatusRequest
)
from app.services.business_admin.agent_service import (
    AgentService
)
router = APIRouter(
    prefix="/business-admin/agents",
    tags=["Business Admin - Agents"]
)


# 1. GET ALL SUPPORT AGENTS

@router.get(
    "",
    response_model=list[UserResponse]
)
def get_all_agents(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):

    service = AgentService(db)
    return service.get_all_agents(
        tenant_id=current_user.tenant_id
    )


# 2. CREATE SUPPORT AGENT

@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_agent(
    data: CreateAgentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):
    service = AgentService(db)
    return service.create_agent(
        tenant_id=current_user.tenant_id,
        data=data
    )


# 3. UPDATE SUPPORT AGENT STATUS

@router.patch(
    "/{agent_id}/status",
    response_model=UserResponse
)
def update_agent_status(
    agent_id: int,
    data: UpdateUserStatusRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):
    service = AgentService(db)
    return service.update_agent_status(
        agent_id=agent_id,
        tenant_id=current_user.tenant_id,
        data=data
    )
