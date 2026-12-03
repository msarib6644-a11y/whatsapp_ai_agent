from sqlalchemy.orm import Session
from app.models.tenant import Tenant


class TenantRepository:
    def __init__(self, db: Session):
        self.db = db

    # 1. GET TENANT BY ID

    def get_by_id(self, tenant_id: int) -> Tenant | None:
        return self.db.query(Tenant).filter(
            Tenant.id == tenant_id
        ).first()
    # 2. GET TENANT BY SLUG

    def get_by_slug(self, slug: str) -> Tenant | None:
        return self.db.query(Tenant).filter(
            Tenant.slug == slug
        ).first()

    # 3. GET ALL TENANTS
    def get_all(self) -> list[Tenant]:
        return self.db.query(Tenant).order_by(
            Tenant.id.desc()
        ).all()
    # 4. CREATE TENANT
    def create(
        self,
        name: str,
        slug: str
    ) -> Tenant:
        tenant = Tenant(
            name=name,
            slug=slug,
            is_active=True
        )
        self.db.add(tenant)
        self.db.flush()
        return tenant
    # 5. UPDATE TENANT STATUS

    def update_status(
        self,
        tenant: Tenant,
        is_active: bool
    ) -> Tenant:
        tenant.is_active = is_active
        self.db.flush()
        return tenant
