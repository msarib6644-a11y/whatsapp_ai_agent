import logging
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.models.knowledge_source import KnowledgeSource
from app.repositories.knowledge_repository import (
    KnowledgeRepository
)
from app.services.shared.document_service import (
    DocumentService
)
from app.schemas.knowledge import (
    FAQCreateRequest,
    WebsiteCreateRequest,
    KnowledgeSourceResponse
)

logger = logging.getLogger(__name__)


class KnowledgeService:
    def __init__(self, db: Session):
        self.db = db
        self.knowledge_repository = KnowledgeRepository(db)
        self.document_service = DocumentService()
    # 1. VALIDATE TENANT ASSIGNMENT

    def _validate_tenant(self, tenant_id: int):
        if tenant_id is None or tenant_id <= 0:
            raise HTTPException(
                status_code=403,
                detail="Invalid tenant assignment"
            )
    # 2. CREATE KNOWLEDGE SOURCE RECORD

    def _create_source(
        self,
        tenant_id: int,
        created_by: int,
        title: str,
        source_type: str,
        content_text: str,
        original_filename: str | None = None,
        file_path: str | None = None,
        source_url: str | None = None
    ) -> KnowledgeSourceResponse:
        self._validate_tenant(tenant_id)
        try:
            source = self.knowledge_repository.create(
                tenant_id=tenant_id,
                created_by=created_by,
                title=title,
                source_type=source_type,
                content_text=content_text,
                original_filename=original_filename,
                file_path=file_path,
                source_url=source_url
            )
            self.db.refresh(source)
            response = KnowledgeSourceResponse.model_validate(
                source
            )
            self.db.commit()
            return response
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Knowledge source conflicts with database constraints"
            )
        except (SQLAlchemyError, ValueError):
            self.db.rollback()
            logger.exception(
                "Unable to create knowledge source"
            )
            raise HTTPException(
                status_code=500,
                detail="Unable to create knowledge source"
            )
    # 3. UPLOAD DOCUMENT

    def create_document(
        self,
        tenant_id: int,
        created_by: int,
        title: str,
        filename: str,
        file_content: bytes
    ) -> KnowledgeSourceResponse:
        self._validate_tenant(tenant_id)
        document = self.document_service.prepare_document(
            title=title,
            filename=filename,
            file_content=file_content
        )
        try:
            file_path = self.document_service.save_document(
                tenant_id=tenant_id,
                document=document
            )
        except (OSError, ValueError):
            logger.exception("Unable to save document")
            raise HTTPException(
                status_code=500,
                detail="Unable to save document"
            )
        try:
            return self._create_source(
                tenant_id=tenant_id,
                created_by=created_by,
                title=document.title,
                source_type="document",
                content_text=document.content_text,
                original_filename=document.original_filename,
                file_path=file_path
            )
        except Exception:
            self.db.rollback()
            try:
                self.document_service.delete_document(
                    tenant_id,
                    file_path
                )
            except (OSError, ValueError):
                logger.exception(
                    "Unable to clean up uploaded document"
                )
            raise
    # 4. CREATE MANUAL FAQ

    def create_faq(
        self,
        tenant_id: int,
        created_by: int,
        data: FAQCreateRequest
    ) -> KnowledgeSourceResponse:
        question = data.question.strip()
        answer = data.answer.strip()
        if not 3 <= len(question) <= 1000:
            raise HTTPException(
                status_code=422,
                detail="Invalid FAQ question length"
            )
        if not 2 <= len(answer) <= 10000:
            raise HTTPException(
                status_code=422,
                detail="Invalid FAQ answer length"
            )
        content_text = (
            f"Question: {question}\n\n"
            f"Answer: {answer}"
        )
        return self._create_source(
            tenant_id=tenant_id,
            created_by=created_by,
            title=question[:255],
            source_type="faq",
            content_text=content_text
        )
    # 5. REGISTER WEBSITE SOURCE

    def create_website(
        self,
        tenant_id: int,
        created_by: int,
        data: WebsiteCreateRequest
    ) -> KnowledgeSourceResponse:
        title = data.title.strip()
        website_url = str(data.url)
        if not 2 <= len(title) <= 255:
            raise HTTPException(
                status_code=422,
                detail="Invalid website title"
            )
        if len(website_url) > 2048:
            raise HTTPException(
                status_code=422,
                detail="Website URL is too long"
            )
        return self._create_source(
            tenant_id=tenant_id,
            created_by=created_by,
            title=title,
            source_type="website",
            content_text=website_url,
            source_url=website_url
        )
    # 6. GET ALL KNOWLEDGE SOURCES

    def get_all_sources(
        self,
        tenant_id: int
    ) -> list[KnowledgeSource]:
        self._validate_tenant(tenant_id)
        return self.knowledge_repository.get_by_tenant_id(
            tenant_id
        )
    # 7. GET SPECIFIC KNOWLEDGE SOURCE

    def get_source_by_id(
        self,
        source_id: int,
        tenant_id: int
    ) -> KnowledgeSource:
        self._validate_tenant(tenant_id)
        source = self.knowledge_repository.get_by_id(
            source_id=source_id,
            tenant_id=tenant_id
        )
        if source is None:
            raise HTTPException(
                status_code=404,
                detail="Knowledge source not found"
            )
        return source
    # 8. DELETE KNOWLEDGE SOURCE

    def delete_source(
        self,
        source_id: int,
        tenant_id: int
    ) -> dict:
        self._validate_tenant(tenant_id)
        try:
            source = self.knowledge_repository.delete(
                source_id=source_id,
                tenant_id=tenant_id
            )
            if source is None:
                raise HTTPException(
                    status_code=404,
                    detail="Knowledge source not found"
                )
            file_path = source.file_path
            self.db.commit()
        except SQLAlchemyError:
            self.db.rollback()
            logger.exception(
                "Unable to delete knowledge source"
            )
            raise HTTPException(
                status_code=500,
                detail="Unable to delete knowledge source"
            )
        # Remove physical file after database deletion

        if file_path:
            try:
                self.document_service.delete_document(
                    tenant_id=tenant_id,
                    file_path=file_path
                )
            except (OSError, ValueError):
                logger.exception(
                    "Knowledge source file cleanup failed"
                )
                return {
                    "message": "Knowledge source deleted, but file cleanup failed",
                    "source_id": source_id,
                    "file_cleanup_pending": True
                }
        return {
            "message": "Knowledge source deleted successfully",
            "source_id": source_id
        }
