import logging
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.models.user import User
from app.core.constants import ROLE_AGENT
from app.core.security import hash_password
from app.repositories.user_repository import UserRepository
from app.repositories.tenant_repository import TenantRepository
from app.schemas.user import (
    CreateAgentRequest,
    UpdateUserStatusRequest,
    UserResponse
)
logger = logging.getLogger(__name__)


class AgentService:

    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepository(db)
        self.tenant_repository = TenantRepository(db)
    # 1. VALIDATE TENANT

    def _validate_tenant(self, tenant_id: int):
        if tenant_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid tenant assignment"
            )
        tenant = self.tenant_repository.get_by_id(
            tenant_id
        )
        if tenant is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        if not tenant.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Tenant is inactive"
            )
    # 2. GET ALL AGENTS

    def get_all_agents(
        self,
        tenant_id: int
    ) -> list[User]:
        self._validate_tenant(tenant_id)
        return self.user_repository.get_agents_by_tenant_id(
            tenant_id
        )
    # 3. GET SPECIFIC AGENT

    def get_agent_by_id(
        self,
        agent_id: int,
        tenant_id: int
    ) -> User:
        self._validate_tenant(tenant_id)
        agent = self.user_repository.get_tenant_agent(
            agent_id=agent_id,
            tenant_id=tenant_id
        )
        if agent is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found"
            )
        return agent
    # 4. CREATE SUPPORT AGENT

    def create_agent(
        self,
        tenant_id: int,
        data: CreateAgentRequest
    ) -> UserResponse:
        self._validate_tenant(tenant_id)
        email = str(data.email).strip().lower()
        existing = self.user_repository.get_by_email(
            email
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )
        try:
            agent = self.user_repository.create(
                full_name=data.full_name,
                email=email,
                hashed_password=hash_password(data.password),
                role=ROLE_AGENT,
                tenant_id=tenant_id
            )
            self.db.refresh(agent)
            response = UserResponse.model_validate(agent)
            self.db.commit()
            return response
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Unable to create agent"
            )

        except (SQLAlchemyError, ValueError):
            self.db.rollback()
            logger.exception("Failed to create agent")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to create agent"
            )
    # 5. UPDATE AGENT STATUS

    def update_agent_status(
        self,
        agent_id: int,
        tenant_id: int,
        data: UpdateUserStatusRequest
    ) -> UserResponse:
        agent = self.get_agent_by_id(
            agent_id=agent_id,
            tenant_id=tenant_id
        )
        try:
            agent = self.user_repository.update_status(
                user=agent,
                is_active=data.is_active
            )
            self.db.refresh(agent)
            response = UserResponse.model_validate(agent)
            self.db.commit()
            return response
        except (SQLAlchemyError, ValueError):
            self.db.rollback()
            logger.exception(
                "Failed to update agent status"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to update agent status"
            )
