from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
# Import models so SQLAlchemy knows about them
from app.models import Tenant, Business, User
# Import API routers
from app.api.routes import (
    auth,
    admin,
    business,
    knowledge
)
# Import frontend router
from app.web.routes import router as web_router


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered WhatsApp Customer Support Agent",
    version="2.0.0"
)
# STATIC FILES


app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)
# ROOT ENDPOINT


@app.get("/api")
def root():

    return {
        "message": "WhatsApp AI Customer Support Agent API",
        "status": "running",
        "version": "2.0.0"
    }

# HEALTH CHECK


@app.get("/health")
def health_check(
    db: Session = Depends(get_db)
):

    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

# API ROUTERS


app.include_router(
    auth.router,
    prefix="/api/v1"
)

app.include_router(
    admin.router,
    prefix="/api/v1"
)

app.include_router(
    business.router,
    prefix="/api/v1"
)

app.include_router(
    knowledge.router,
    prefix="/api/v1"
)
# FRONTEND ROUTER

app.include_router(web_router)
