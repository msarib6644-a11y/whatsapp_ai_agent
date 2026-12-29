from typing import Optional
from fastapi import Depends, Request, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.api.dependencies import get_current_user
from app.core.constants import (
    ROLE_SUPER_ADMIN,
    ROLE_BUSINESS_ADMIN,
    ROLE_AGENT
)

WEB_SESSION_COOKIE = "web_access_token"
# ROLE-BASED DASHBOARD MAPPING

ROLE_DASHBOARDS = {
    ROLE_SUPER_ADMIN: "/super-admin",
    ROLE_BUSINESS_ADMIN: "/business-admin",
    ROLE_AGENT: "/agent"
}
# GET AUTHENTICATED WEB USER


def get_web_user(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]:
    token = request.cookies.get(WEB_SESSION_COOKIE)
    if not token:
        return None
    try:
        return get_current_user(
            credentials=HTTPAuthorizationCredentials(
                scheme="Bearer",
                credentials=token
            ),
            db=db
        )
    except HTTPException as error:
        if error.status_code in (401, 403):
            return None
        raise
