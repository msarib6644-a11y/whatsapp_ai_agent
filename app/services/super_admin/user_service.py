from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.models.user import User
from app.core.constants import ROLE_BUSINESS_ADMIN
from app.core.security import hash_password
from app.repositories.user_repository import UserRepository
from app.repositories.tenant_repository import TenantRepository
from app.schemas.super_admin.user import (
    CreateBusinessAdminRequest
)
from app.schemas.user import UpdateUserStatusRequest


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepository(db)
        self.tenant_repository = TenantRepository(db)
    # 1. GET ALL PLATFORM USERS

    def get_all_users(self) -> list[User]:
        return self.user_repository.get_all()
    # 2. GET USER BY ID

    def get_user_by_id(
        self,
        user_id: int
    ) -> User:
        user = self.user_repository.get_by_id(
            user_id
        )
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user

    # 3. CREATE BUSINESS ADMIN
    def create_business_admin(
        self,
        tenant_id: int,
        data: CreateBusinessAdminRequest
    ) -> User:
        # Verify tenant existence
        tenant = self.tenant_repository.get_by_id(
            tenant_id
        )
        if tenant is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        # Verify tenant status
        if not tenant.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot create admin for inactive tenant"
            )
        # Normalize email
        email = str(data.email).strip().lower()
        # Check duplicate email
        existing = self.user_repository.get_by_email(
            email
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )
        try:
            admin = self.user_repository.create(
                full_name=data.full_name,
                email=email,
                hashed_password=hash_password(data.password),
                role=ROLE_BUSINESS_ADMIN,
                tenant_id=tenant.id
            )
            self.db.commit()
            return admin
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Unable to create business administrator"
            )
        except SQLAlchemyError:
            self.db.rollback()
            raise
    # 4. UPDATE USER STATUS

    def update_user_status(
        self,
        user_id: int,
        data: UpdateUserStatusRequest,
        current_user: User
    ) -> User:
        user = self.get_user_by_id(user_id)
        # Prevent Super Admin from changing
        # their own account status
        if user.id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot change your own account status"
            )
        try:
            user = self.user_repository.update_status(
                user=user,
                is_active=data.is_active
            )
            self.db.commit()
            return user
        except SQLAlchemyError:
            self.db.rollback()
            raise
