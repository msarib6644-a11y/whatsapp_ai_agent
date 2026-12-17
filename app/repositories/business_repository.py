from sqlalchemy.orm import Session
from app.models.business import Business


class BusinessRepository:
    def __init__(self, db: Session):
        self.db = db
    # 1. GET BUSINESS BY TENANT ID

    def get_by_tenant_id(
        self,
        tenant_id: int
    ) -> Business | None:
        return self.db.query(Business).filter(
            Business.tenant_id == tenant_id
        ).first()
    # 2. UPDATE BUSINESS PROFILE

    def update_profile(
        self,
        business: Business,
        update_data: dict
    ) -> Business:
        allowed_fields = {
            "name",
            "support_email",
            "phone",
            "website_url"
        }

        for field, value in update_data.items():
            if field not in allowed_fields:
                raise ValueError(
                    f"Invalid business field: {field}"
                )
            setattr(business, field, value)
        self.db.flush()
        return business
