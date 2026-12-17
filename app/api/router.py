from app.api.routes.business_admin.router import (
    router as business_admin_router
)
from app.api.routes.super_admin.router import (
    router as super_admin_router
)
from fastapi import APIRouter
from app.api.routes import (
    auth,
    admin,
    business,
    knowledge
)

# CENTRAL API ROUTER
api_router = APIRouter(prefix="/api/v1")
# AUTHENTICATION
api_router.include_router(auth.router)
# ADMIN MANAGEMENT
api_router.include_router(super_admin_router)
api_router.include_router(admin.router)
# BUSINESS MANAGEMENT
api_router.include_router(business.router)
# KNOWLEDGE BASE MANAGEMENT
api_router.include_router(knowledge.router)
api_router.include_router(business_admin_router)
