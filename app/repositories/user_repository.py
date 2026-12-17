from app.core.constants import ROLE_AGENT
from sqlalchemy.orm import Session
from app.models.user import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    # 1. GET USER BY ID
    def get_by_id(self, user_id: int) -> User | None:
        return self.db.query(User).filter(
            User.id == user_id
        ).first()

    # 2. GET USER BY EMAIL
    def get_by_email(self, email: str) -> User | None:

        return self.db.query(User).filter(
            User.email == email.strip().lower()
        ).first()
    # 3. GET ALL USERS
    # Platform-level operation

    def get_all(self) -> list[User]:

        return self.db.query(User).order_by(
            User.id.desc()
        ).all()

    # 4. GET USERS BY TENANT
    def get_by_tenant_id(
        self,
        tenant_id: int
    ) -> list[User]:
        return self.db.query(User).filter(
            User.tenant_id == tenant_id
        ).order_by(
            User.id.desc()
        ).all()
    # 5. GET SPECIFIC USER WITHIN A TENANT

    def get_tenant_user(
        self,
        user_id: int,
        tenant_id: int
    ) -> User | None:
        return self.db.query(User).filter(
            User.id == user_id,
            User.tenant_id == tenant_id
        ).first()

    # 6. CREATE USER
    def create(
        self,
        full_name: str,
        email: str,
        hashed_password: str,
        role: str,
        tenant_id: int | None = None
    ) -> User:
        user = User(
            full_name=full_name,
            email=email.strip().lower(),
            hashed_password=hashed_password,
            role=role,
            tenant_id=tenant_id,
            is_active=True
        )
        self.db.add(user)
        self.db.flush()
        return user
    # 7. UPDATE USER STATUS

    def update_status(
        self,
        user: User,
        is_active: bool
    ) -> User:
        user.is_active = is_active
        self.db.flush()
        return user

    # 8. GET ALL AGENTS WITHIN A TENANT
    def get_agents_by_tenant_id(
        self,
        tenant_id: int
    ) -> list[User]:
        return self.db.query(User).filter(
            User.tenant_id == tenant_id,
            User.role == ROLE_AGENT
        ).order_by(
            User.id.desc()
        ).all()
    # 9. GET SPECIFIC AGENT WITHIN A TENANT

    def get_tenant_agent(
        self,
        agent_id: int,
        tenant_id: int
    ) -> User | None:

        return self.db.query(User).filter(
            User.id == agent_id,
            User.tenant_id == tenant_id,
            User.role == ROLE_AGENT
        ).first()
