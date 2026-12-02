from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.models.tenant import Tenant
from app.schemas.auth import (
    LoginRequest,
    TokenResponse
)
from app.schemas.user import UserResponse
from app.core.security import (
    verify_password,
    create_access_token
)
from app.api.dependencies import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

# USER LOGIN
# Platform Admin, Business Admin and Agent


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    # Normalize email
    email = str(data.email).lower()
    # Find user
    user = db.query(User).filter(
        User.email == email
    ).first()
    # Verify email and password
    if not user or not verify_password(
        data.password,
        user.hashed_password
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Check user status
    if not user.is_active:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive"
        )

    # Check business/tenant status
    if user.tenant_id is not None:

        tenant = db.query(Tenant).filter(
            Tenant.id == user.tenant_id
        ).first()
        if not tenant or not tenant.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Business account is inactive"
            )

    # Generate JWT token
    token = create_access_token(
        user_id=user.id,
        role=user.role,
        tenant_id=user.tenant_id
    )

    return TokenResponse(
        access_token=token
    )


# GET CURRENT USER PROFILE


@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(
        get_current_user
    )
):

    return current_user
