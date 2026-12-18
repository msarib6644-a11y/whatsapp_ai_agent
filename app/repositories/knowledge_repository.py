from sqlalchemy.orm import Session
from app.models.knowledge_source import KnowledgeSource


class KnowledgeRepository:
    def __init__(self, db: Session):
        self.db = db
    # 1. GET ALL KNOWLEDGE SOURCES WITHIN A TENANT

    def get_by_tenant_id(
        self,
        tenant_id: int
    ) -> list[KnowledgeSource]:
        return self.db.query(KnowledgeSource).filter(
            KnowledgeSource.tenant_id == tenant_id
        ).order_by(
            KnowledgeSource.created_at.desc(),
            KnowledgeSource.id.desc()
        ).all()
    # 2. GET SPECIFIC KNOWLEDGE SOURCE WITHIN A TENANT

    def get_by_id(
        self,
        source_id: int,
        tenant_id: int
    ) -> KnowledgeSource | None:
        return self.db.query(KnowledgeSource).filter(
            KnowledgeSource.id == source_id,
            KnowledgeSource.tenant_id == tenant_id
        ).first()
    # 3. CREATE KNOWLEDGE SOURCE

    def create(
        self,
        tenant_id: int,
        created_by: int,
        title: str,
        source_type: str,
        content_text: str,
        original_filename: str | None = None,
        file_path: str | None = None,
        source_url: str | None = None
    ) -> KnowledgeSource:
        source = KnowledgeSource(
            tenant_id=tenant_id,
            created_by=created_by,
            title=title,
            source_type=source_type,
            content_text=content_text,
            original_filename=original_filename,
            file_path=file_path,
            source_url=source_url,
            is_active=True
        )
        self.db.add(source)
        self.db.flush()
        return source
    # 4. DELETE KNOWLEDGE SOURCE WITHIN A TENANT

    def delete(
        self,
        source_id: int,
        tenant_id: int
    ) -> KnowledgeSource | None:
        source = self.get_by_id(
            source_id=source_id,
            tenant_id=tenant_id
        )
        if source is None:
            return None
        self.db.delete(source)
        self.db.flush()
        return source
