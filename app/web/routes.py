from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)
router = APIRouter(tags=["Frontend"])


@router.get("/", include_in_schema=False)
def home():
    return RedirectResponse(
        url="/login",
        status_code=303
    )


@router.get("/login", include_in_schema=False)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


@router.get("/workspace", include_in_schema=False)
def workspace_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="workspace.html",
        context={}
    )


@router.get("/knowledge", include_in_schema=False)
def knowledge_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="knowledge.html",
        context={}
    )
