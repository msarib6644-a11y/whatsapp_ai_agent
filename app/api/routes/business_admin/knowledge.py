
from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    Form,
    status
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User

from app.core.constants import ROLE_BUSINESS_ADMIN
from app.api.dependencies import require_roles

from app.schemas.knowledge import (
    FAQCreateRequest,
    WebsiteCreateRequest,
    KnowledgeSourceResponse
)

from app.services.business_admin.knowledge_service import (
    KnowledgeService
)

from app.services.shared.document_service import (
    MAX_FILE_SIZE
)


router = APIRouter(
    prefix="/business-admin/knowledge-sources",
    tags=["Business Admin - Knowledge Base"]
)


# 1. UPLOAD DOCUMENT

@router.post(
    "/documents",
    response_model=KnowledgeSourceResponse,
    status_code=status.HTTP_201_CREATED
)
def upload_document(
    title: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):

    service = KnowledgeService(db)

    try:

        file_content = file.file.read(
            MAX_FILE_SIZE + 1
        )

        return service.create_document(
            tenant_id=current_user.tenant_id,
            created_by=current_user.id,
            title=title,
            filename=file.filename or "",
            file_content=file_content
        )

    finally:
        file.file.close()


# 2. CREATE FAQ

@router.post(
    "/faqs",
    response_model=KnowledgeSourceResponse,
    status_code=status.HTTP_201_CREATED
)
def create_faq(
    data: FAQCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):

    service = KnowledgeService(db)

    return service.create_faq(
        tenant_id=current_user.tenant_id,
        created_by=current_user.id,
        data=data
    )


# 3. REGISTER WEBSITE

@router.post(
    "/websites",
    response_model=KnowledgeSourceResponse,
    status_code=status.HTTP_201_CREATED
)
def create_website(
    data: WebsiteCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):

    service = KnowledgeService(db)

    return service.create_website(
        tenant_id=current_user.tenant_id,
        created_by=current_user.id,
        data=data
    )


# 4. GET ALL KNOWLEDGE SOURCES

@router.get(
    "",
    response_model=list[KnowledgeSourceResponse]
)
def get_all_sources(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):

    service = KnowledgeService(db)

    return service.get_all_sources(
        tenant_id=current_user.tenant_id
    )


# 5. GET SPECIFIC KNOWLEDGE SOURCE

@router.get(
    "/{source_id}",
    response_model=KnowledgeSourceResponse
)
def get_source_by_id(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):

    service = KnowledgeService(db)

    return service.get_source_by_id(
        source_id=source_id,
        tenant_id=current_user.tenant_id
    )


# 6. DELETE KNOWLEDGE SOURCE

@router.delete(
    "/{source_id}"
)
def delete_source(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(ROLE_BUSINESS_ADMIN)
    )
):

    service = KnowledgeService(db)

    return service.delete_source(
        source_id=source_id,
        tenant_id=current_user.tenant_id
    )
