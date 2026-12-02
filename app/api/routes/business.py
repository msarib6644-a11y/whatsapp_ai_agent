import logging
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.db.session import get_db
from app.models.user import User
from app.models.business import Business
from app.schemas.business import (
    BusinessResponse,
    BusinessUpdateRequest
)
from app.api.dependencies import (
    get_current_user,
    require_roles
)
logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/businesses",
    tags=["Business Management"]
)
# 1. GET BUSINESS PROFILE


@router.get(
    "/me",
    response_model=BusinessResponse
)
def get_my_business(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.tenant_id is None:
        raise HTTPException(
            status_code=400,
            detail="Platform administrators do not have a business profile"
        )
    business = db.query(Business).filter(
        Business.tenant_id == current_user.tenant_id
    ).first()
    if not business:
        raise HTTPException(
            status_code=404,
            detail="Business not found"
        )
    return business

# 2. UPDATE BUSINESS PROFILE
# Business Admin Only


@router.patch(
    "/me",
    response_model=BusinessResponse
)
def update_my_business(
    data: BusinessUpdateRequest,
    current_user: User = Depends(
        require_roles("business_admin")
    ),
    db: Session = Depends(get_db)
):
    business = db.query(Business).filter(
        Business.tenant_id == current_user.tenant_id
    ).first()
    if not business:
        raise HTTPException(
            status_code=404,
            detail="Business not found"
        )
    update_data = data.model_dump(
        exclude_unset=True
    )
    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )
    try:
        for field, value in update_data.items():
            setattr(business, field, value)
        db.flush()
        db.refresh(business)
        response = BusinessResponse.model_validate(business)
        db.commit()
        return response
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Business update conflicts with database constraints"
        )
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to update business profile")
        raise HTTPException(
            status_code=500,
            detail="Unable to update business profile"
        )
