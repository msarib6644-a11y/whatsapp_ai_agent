from fastapi import APIRouter
from app.api.routes.business_admin import (
    profile,
    agents,
    dashboard,
    knowledge
)

router = APIRouter()

# BUSINESS PROFILE ROUTES
router.include_router(profile.router)

# SUPPORT AGENT ROUTES
router.include_router(agents.router)

# BUSINESS DASHBOARD ROUTES
router.include_router(dashboard.router)

# KNOWLEDGE BASE ROUTES
router.include_router(knowledge.router)
