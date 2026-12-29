from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Request, Depends, Response
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPAuthorizationCredentials
from app.models.user import User
from app.api.dependencies import (
    get_current_user,
    bearer_scheme
)
from app.core.constants import (
    ROLE_SUPER_ADMIN,
    ROLE_BUSINESS_ADMIN,
    ROLE_AGENT
)
from app.web.dependencies import (
    WEB_SESSION_COOKIE,
    ROLE_DASHBOARDS,
    get_web_user
)
# TEMPLATE CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)
router = APIRouter(tags=["Frontend"])
# 1. HOME PAGE


@router.get("/", include_in_schema=False)
def home():
    return RedirectResponse(
        url="/login",
        status_code=303
    )
# 2. LOGIN PAGE


@router.get("/login", include_in_schema=False)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )
# 3. LEGACY WORKSPACE PAGE

@router.get("/workspace", include_in_schema=False)
def workspace_page(
    current_user: Optional[User] = Depends(get_web_user)
):

    destination = (
        ROLE_DASHBOARDS[current_user.role]
        if current_user is not None
        else "/login"
    )

    return RedirectResponse(
        url=destination,
        status_code=303,
        headers={"Cache-Control": "no-store"}
    )
# 4. LEGACY KNOWLEDGE PAGE


@router.get("/knowledge", include_in_schema=False)
def knowledge_page(
    current_user: Optional[User] = Depends(get_web_user)
):

    if current_user is None:

        destination = "/login"

    elif current_user.role == ROLE_BUSINESS_ADMIN:

        destination = "/business-admin/knowledge"

    else:

        destination = ROLE_DASHBOARDS[current_user.role]

    return RedirectResponse(
        url=destination,
        status_code=303,
        headers={"Cache-Control": "no-store"}
    )
# 5. CREATE AUTHENTICATED WEB SESSION


@router.post("/web/session", include_in_schema=False)
def create_web_session(
    request: Request,
    response: Response,
    current_user: User = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    )
):
    local_development = (
        request.url.scheme == "http"
        and request.url.hostname in (
            "localhost",
            "127.0.0.1",
            "::1"
        )
    )
    response.set_cookie(
        key=WEB_SESSION_COOKIE,
        value=credentials.credentials,
        httponly=True,
        secure=not local_development,
        samesite="strict",
        path="/"
    )
    response.headers["Cache-Control"] = "no-store"
    return {
        "role": current_user.role,
        "redirect_url": ROLE_DASHBOARDS[current_user.role]
    }
# 6. CLEAR WEB SESSION


@router.delete("/web/session", include_in_schema=False)
def clear_web_session():
    response = Response(status_code=204)
    response.delete_cookie(
        key=WEB_SESSION_COOKIE,
        path="/"
    )
    response.headers["Cache-Control"] = "no-store"
    return response
# 7. SHARED DASHBOARD ACCESS CONTROL


def render_dashboard(
    request: Request,
    current_user: Optional[User],
    required_role: str,
    template_name: str
):
    # Check authentication
    if current_user is None:
        return RedirectResponse(
            url="/login",
            status_code=303,
            headers={"Cache-Control": "no-store"}
        )
    # Check user role
    if current_user.role != required_role:
        return RedirectResponse(
            url=ROLE_DASHBOARDS[current_user.role],
            status_code=303,
            headers={"Cache-Control": "no-store"}
        )
    # Render authorized dashboard
    return templates.TemplateResponse(
        request=request,
        name=template_name,
        context={
            "user": {
                "id": current_user.id,
                "full_name": current_user.full_name,
                "role": current_user.role
            }
        },
        headers={"Cache-Control": "no-store"}
    )
# 8. SUPER ADMIN DASHBOARD


@router.get("/super-admin", include_in_schema=False)
def super_admin_dashboard(
    request: Request,
    current_user: Optional[User] = Depends(get_web_user)
):
    return render_dashboard(
        request=request,
        current_user=current_user,
        required_role=ROLE_SUPER_ADMIN,
        template_name="super_admin/dashboard.html"
    )
# 9. BUSINESS ADMIN DASHBOARD


@router.get("/business-admin", include_in_schema=False)
def business_admin_dashboard(
    request: Request,
    current_user: Optional[User] = Depends(get_web_user)
):
    return render_dashboard(
        request=request,
        current_user=current_user,
        required_role=ROLE_BUSINESS_ADMIN,
        template_name="business_admin/dashboard.html"
    )
# 10. BUSINESS ADMIN KNOWLEDGE BASE


@router.get(
    "/business-admin/knowledge",
    include_in_schema=False
)
def business_admin_knowledge(
    request: Request,
    current_user: Optional[User] = Depends(get_web_user)
):
    return render_dashboard(
        request=request,
        current_user=current_user,
        required_role=ROLE_BUSINESS_ADMIN,
        template_name="business_admin/knowledge.html"
    )
# 11. SUPPORT AGENT WORKSPACE


@router.get("/agent", include_in_schema=False)
def agent_workspace(
    request: Request,
    current_user: Optional[User] = Depends(get_web_user)
):
    return render_dashboard(
        request=request,
        current_user=current_user,
        required_role=ROLE_AGENT,
        template_name="agent/workspace.html"
    )
