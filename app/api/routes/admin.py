from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db

from app.models.user import User
from app.models.tenant import Tenant
from app.models.business import Business

from app.schemas.tenant import (
    TenantCreateRequest,
    TenantResponse,
    TenantStatusUpdate
)

from app.schemas.user import (
    UserResponse,
    CreateAgentRequest,
    UpdateUserStatusRequest
)

from app.core.security import hash_password

from app.api.dependencies import require_roles


router = APIRouter(
    prefix="/admin",
    tags=["Admin Management"]
)


# ==========================================
# 1. CREATE TENANT
# Platform Admin Only
# ==========================================

@router.post(
    "/tenants",
    response_model=TenantResponse,
    status_code=status.HTTP_201_CREATED
)
def create_tenant(
    data: TenantCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("platform_admin")
    )
):

    existing = db.query(Tenant).filter(
        Tenant.slug == data.slug
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Tenant slug already exists"
        )

    try:

        tenant = Tenant(
            name=data.name,
            slug=data.slug
        )

        db.add(tenant)
        db.flush()

        business = Business(
            tenant_id=tenant.id,
            name=data.name,
            support_email=(
                str(data.support_email)
                if data.support_email else None
            )
        )

        db.add(business)

        db.commit()
        db.refresh(tenant)

        return tenant

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to create tenant"
        )


# ==========================================
# 2. GET ALL TENANTS
# Platform Admin Only
# ==========================================

@router.get(
    "/tenants",
    response_model=list[TenantResponse]
)
def get_all_tenants(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("platform_admin")
    )
):

    return db.query(Tenant).order_by(
        Tenant.id.desc()
    ).all()


# ==========================================
# 3. UPDATE TENANT STATUS
# Platform Admin Only
# ==========================================

@router.patch(
    "/tenants/{tenant_id}/status",
    response_model=TenantResponse
)
def update_tenant_status(
    tenant_id: int,
    data: TenantStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("platform_admin")
    )
):

    tenant = db.query(Tenant).filter(
        Tenant.id == tenant_id
    ).first()

    if not tenant:
        raise HTTPException(
            status_code=404,
            detail="Tenant not found"
        )

    tenant.is_active = data.is_active

    db.commit()
    db.refresh(tenant)

    return tenant


# ==========================================
# 4. GET USERS
# Platform Admin: All Users
# Business Admin: Own Business Users
# ==========================================

@router.get(
    "/users",
    response_model=list[UserResponse]
)
def get_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            "platform_admin",
            "business_admin"
        )
    )
):

    query = db.query(User)

    if current_user.role == "business_admin":

        query = query.filter(
            User.tenant_id == current_user.tenant_id
        )

    return query.order_by(
        User.id.desc()
    ).all()


# ==========================================
# 5. CREATE AGENT
# Business Admin Only
# ==========================================

@router.post(
    "/users/agents",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_agent(
    data: CreateAgentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("business_admin")
    )
):

    email = str(data.email).lower()

    existing = db.query(User).filter(
        User.email == email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    agent = User(
        tenant_id=current_user.tenant_id,
        full_name=data.full_name,
        email=email,
        hashed_password=hash_password(data.password),
        role="agent",
        is_active=True
    )

    db.add(agent)

    try:

        db.commit()
        db.refresh(agent)

        return agent

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to create agent"
        )


# ==========================================
# 6. UPDATE USER STATUS
# Platform Admin and Business Admin
# ==========================================

@router.patch(
    "/users/{user_id}/status",
    response_model=UserResponse
)
def update_user_status(
    user_id: int,
    data: UpdateUserStatusRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            "platform_admin",
            "business_admin"
        )
    )
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if current_user.role == "business_admin":

        if user.tenant_id != current_user.tenant_id:
            raise HTTPException(
                status_code=403,
                detail="Cannot manage users from another business"
            )

        if user.role != "agent":
            raise HTTPException(
                status_code=403,
                detail="You can only manage agents"
            )

    else:

        if user.id == current_user.id:
            raise HTTPException(
                status_code=400,
                detail="You cannot deactivate your own account"
            )

    user.is_active = data.is_active

    db.commit()
    db.refresh(user)

    return user


# ==========================================
# 7. CREATE BUSINESS ADMIN
# Platform Admin Only
# ==========================================

@router.post(
    "/tenants/{tenant_id}/admins",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_business_admin(
    tenant_id: int,
    data: CreateAgentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("platform_admin")
    )
):

    # Check whether tenant exists

    tenant = db.query(Tenant).filter(
        Tenant.id == tenant_id
    ).first()

    if not tenant:
        raise HTTPException(
            status_code=404,
            detail="Tenant not found"
        )

    # Check tenant status

    if not tenant.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot create admin for inactive tenant"
        )

    # Normalize email

    email = str(data.email).lower()

    # Check duplicate email

    existing = db.query(User).filter(
        User.email == email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    # Create business administrator

    admin = User(
        tenant_id=tenant.id,
        full_name=data.full_name,
        email=email,
        hashed_password=hash_password(data.password),
        role="business_admin",
        is_active=True
    )

    db.add(admin)

    try:

        db.commit()
        db.refresh(admin)

        return admin

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to create business administrator"
        )
