from pathlib import Path
from uuid import uuid4
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form,
    status
)
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.models.knowledge_source import KnowledgeSource

from app.schemas.knowledge import (
    FAQCreateRequest,
    WebsiteCreateRequest,
    KnowledgeSourceResponse
)

from app.api.dependencies import require_roles
from app.services.document_processor import (
    extract_text,
    ALLOWED_EXTENSIONS
)

router = APIRouter(
    prefix="/knowledge-sources",
    tags=["Knowledge Base Management"]
)

# File storage configuration

UPLOAD_DIR = Path("uploads/knowledge")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

# 1. UPLOAD DOCUMENT
# PDF, TXT, DOCX


@router.post(
    "/documents",
    response_model=KnowledgeSourceResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_document(
    title: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(
        require_roles("business_admin")
    ),
    db: Session = Depends(get_db)

):

    if not title.strip():
        raise HTTPException(
            status_code=422,
            detail="Document title cannot be empty"
        )

    filename = file.filename or ""
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT and DOCX files are supported"
        )
    file_content = await file.read(
        MAX_FILE_SIZE + 1
    )
    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 10 MB"
        )
    try:

        extracted_text = extract_text(
            file_content,
            extension
        )
    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the uploaded document"
        )
    # Create tenant-specific directory

    tenant_dir = UPLOAD_DIR / str(
        current_user.tenant_id
    )
    tenant_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generate a unique server-side filename
    stored_filename = f"{uuid4().hex}{extension}"
    file_path = tenant_dir / stored_filename

    try:

        file_path.write_bytes(file_content)
        knowledge_source = KnowledgeSource(
            tenant_id=current_user.tenant_id,
            created_by=current_user.id,
            title=title.strip(),
            source_type="document",
            original_filename=Path(filename).name,
            file_path=str(file_path),
            content_text=extracted_text
        )
        db.add(knowledge_source)
        db.commit()
        db.refresh(knowledge_source)
        return knowledge_source
    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Unable to save knowledge source"
        )
    finally:
        await file.close()


# 2. CREATE MANUAL FAQ

@router.post(
    "/faqs",
    response_model=KnowledgeSourceResponse,
    status_code=status.HTTP_201_CREATED
)
def create_faq(

    data: FAQCreateRequest,
    current_user: User = Depends(
        require_roles("business_admin")
    ),
    db: Session = Depends(get_db)

):

    question = data.question.strip()
    answer = data.answer.strip()
    knowledge_source = KnowledgeSource(
        tenant_id=current_user.tenant_id,
        created_by=current_user.id,
        title=question,
        source_type="faq",
        content_text=(
            f"Question: {question}\n\n"
            f"Answer: {answer}"
        )

    )
    db.add(knowledge_source)
    db.commit()
    db.refresh(knowledge_source)
    return knowledge_source


# 3. REGISTER WEBSITE URL


@router.post(
    "/websites",
    response_model=KnowledgeSourceResponse,
    status_code=status.HTTP_201_CREATED
)
def add_website(

    data: WebsiteCreateRequest,
    current_user: User = Depends(
        require_roles("business_admin")
    ),
    db: Session = Depends(get_db)

):

    website_url = str(data.url)
    knowledge_source = KnowledgeSource(
        tenant_id=current_user.tenant_id,
        created_by=current_user.id,
        title=data.title.strip(),
        source_type="website",
        source_url=website_url,
        content_text=website_url

    )

    db.add(knowledge_source)
    db.commit()
    db.refresh(knowledge_source)
    return knowledge_source

# 4. GET ALL KNOWLEDGE SOURCES
# Current Business Only


@router.get(
    "/",
    response_model=list[KnowledgeSourceResponse]
)
def get_knowledge_sources(
    current_user: User = Depends(
        require_roles("business_admin")
    ),
    db: Session = Depends(get_db)
):

    return db.query(KnowledgeSource).filter(
        KnowledgeSource.tenant_id == current_user.tenant_id
    ).order_by(
        KnowledgeSource.created_at.desc()
    ).all()

# 5. GET SINGLE KNOWLEDGE SOURCE


@router.get(
    "/{source_id}",
    response_model=KnowledgeSourceResponse
)
def get_knowledge_source(

    source_id: int,
    current_user: User = Depends(
        require_roles("business_admin")
    ),
    db: Session = Depends(get_db)

):

    source = db.query(KnowledgeSource).filter(
        KnowledgeSource.id == source_id,
        KnowledgeSource.tenant_id == current_user.tenant_id
    ).first()

    if not source:
        raise HTTPException(
            status_code=404,
            detail="Knowledge source not found"
        )
    return source

# 6. DELETE KNOWLEDGE SOURCE


@router.delete(
    "/{source_id}"
)
def delete_knowledge_source(
    source_id: int,
    current_user: User = Depends(
        require_roles("business_admin")
    ),
    db: Session = Depends(get_db)
):

    source = db.query(KnowledgeSource).filter(
        KnowledgeSource.id == source_id,
        KnowledgeSource.tenant_id == current_user.tenant_id
    ).first()

    if not source:
        raise HTTPException(
            status_code=404,
            detail="Knowledge source not found"
        )

    stored_file = (
        Path(source.file_path)
        if source.file_path else None
    )

    db.delete(source)
    db.commit()

    # Remove the physical file after successful DB deletion

    if stored_file:
        stored_file.unlink(missing_ok=True)
    return {
        "message": "Knowledge source deleted successfully",
        "source_id": source_id
    }
