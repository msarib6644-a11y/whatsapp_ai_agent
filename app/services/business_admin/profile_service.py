import logging
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.models.business import Business
from app.repositories.business_repository import (
    BusinessRepository
)
from app.schemas.business import (
    BusinessResponse,
    BusinessUpdateRequest
)

logger = logging.getLogger(__name__)


class BusinessProfileService:
    def __init__(self, db: Session):

        self.db = db
        self.business_repository = BusinessRepository(db)
    # 1. GET BUSINESS PROFILE

    def get_my_business(
        self,
        tenant_id: int
    ) -> Business:

        if tenant_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid tenant assignment"
            )
        business = self.business_repository.get_by_tenant_id(
            tenant_id
        )

        if business is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Business not found"
            )
        return business
    # 2. UPDATE BUSINESS PROFILE

    def update_my_business(
        self,
        tenant_id: int,
        data: BusinessUpdateRequest
    ) -> BusinessResponse:
        business = self.get_my_business(tenant_id)
        update_data = data.model_dump(
            exclude_unset=True
        )
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update"
            )

        try:
            business = self.business_repository.update_profile(
                business=business,
                update_data=update_data
            )
            self.db.refresh(business)
            response = BusinessResponse.model_validate(
                business
            )
            self.db.commit()
            return response
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Business update conflicts with database constraints"
            )

        except (SQLAlchemyError, ValueError):
            self.db.rollback()
            logger.exception(
                "Failed to update business profile"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to update business profile"
            )
