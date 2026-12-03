from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.models.tenant import Tenant
from app.models.business import Business
from app.repositories.tenant_repository import TenantRepository
from app.schemas.super_admin.tenant import (
    TenantCreateRequest,
    TenantStatusUpdate
)


class TenantService:
    def __init__(self, db: Session):
        self.db = db
        self.tenant_repository = TenantRepository(db)

    # 1. CREATE TENANT AND BUSINESS PROFILE
    def create_tenant(
        self,
        data: TenantCreateRequest
    ) -> Tenant:

        existing = self.tenant_repository.get_by_slug(
            data.slug
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Tenant slug already exists"
            )
        try:
            tenant = self.tenant_repository.create(
                name=data.name,
                slug=data.slug
            )
            # Create associated business profile
            tenant.business = Business(
                name=data.name,
                support_email=(
                    str(data.support_email)
                    if data.support_email else None
                )
            )
            # Save both records in one transaction
            self.db.commit()
            return tenant
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Unable to create tenant"
            )
        except SQLAlchemyError:
            self.db.rollback()
            raise

    # 2. GET ALL TENANTS
    def get_all_tenants(self) -> list[Tenant]:
        return self.tenant_repository.get_all()

    # 3. GET TENANT BY ID
    def get_tenant_by_id(
        self,
        tenant_id: int
    ) -> Tenant:
        tenant = self.tenant_repository.get_by_id(
            tenant_id
        )
        if tenant is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        return tenant

    # 4. UPDATE TENANT STATUS
    def update_tenant_status(
        self,
        tenant_id: int,
        data: TenantStatusUpdate
    ) -> Tenant:
        tenant = self.get_tenant_by_id(tenant_id)
        try:
            tenant = self.tenant_repository.update_status(
                tenant=tenant,
                is_active=data.is_active
            )
            self.db.commit()
            return tenant
        except SQLAlchemyError:
            self.db.rollback()
            raise
