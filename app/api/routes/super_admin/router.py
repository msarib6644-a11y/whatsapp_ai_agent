from fastapi import APIRouter
from app.api.routes.super_admin import (
    tenants,
    users,
    dashboard
)
router = APIRouter()
# Super Admin Tenant Routes
router.include_router(tenants.router)
# Super Admin User Routes
router.include_router(users.router)
# Super Admin Dashboard Routes
router.include_router(dashboard.router)
