from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
# Import database models
from app.models import Tenant, Business, User
# Import centralized API router
from app.api.router import api_router
# Import frontend router
from app.web.routes import router as web_router

# FASTAPI APPLICATION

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

# ROOT API ENDPOINT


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


# CENTRALIZED API ROUTER
app.include_router(api_router)
# FRONTEND ROUTER
app.include_router(web_router)
