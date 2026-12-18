from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4
from fastapi import HTTPException
from app.services.document_processor import (
    extract_text,
    ALLOWED_EXTENSIONS
)
UPLOAD_DIR = Path("uploads/knowledge")
MAX_FILE_SIZE = 10 * 1024 * 1024


@dataclass(frozen=True)
class ProcessedDocument:
    title: str
    original_filename: str
    extension: str
    content_text: str
    file_content: bytes


class DocumentService:

    def __init__(self, upload_dir: Path = UPLOAD_DIR):
        self.upload_dir = Path(upload_dir)
    # 1. VALIDATE AND EXTRACT DOCUMENT TEXT

    def prepare_document(
        self,
        title: str,
        filename: str,
        file_content: bytes
    ) -> ProcessedDocument:
        title = title.strip()
        if not title or len(title) > 255:
            raise HTTPException(
                status_code=422,
                detail="Document title must contain 1 to 255 characters"
            )
        original_filename = Path(
            filename.replace("\\", "/")
        ).name
        if len(original_filename) > 255:
            raise HTTPException(
                status_code=422,
                detail="Filename is too long"
            )
        extension = Path(
            original_filename
        ).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only PDF, TXT and DOCX files are supported"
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
            content_text = extract_text(
                file_content,
                extension
            )
        except Exception as error:
            raise HTTPException(
                status_code=400,
                detail="Unable to extract readable text from document"
            ) from error
        return ProcessedDocument(
            title=title,
            original_filename=original_filename,
            extension=extension,
            content_text=content_text,
            file_content=file_content
        )
    # 2. GET TENANT STORAGE DIRECTORY

    def _get_tenant_directory(
        self,
        tenant_id: int
    ) -> Path:
        if tenant_id is None or tenant_id <= 0:
            raise ValueError("Invalid tenant ID")
        tenant_dir = self.upload_dir / str(tenant_id)
        expected_path = (
            self.upload_dir.resolve() / str(tenant_id)
        )
        if tenant_dir.resolve() != expected_path:
            raise ValueError("Invalid tenant storage path")
        return tenant_dir
    # 3. SAVE DOCUMENT

    def save_document(
        self,
        tenant_id: int,
        document: ProcessedDocument
    ) -> str:
        tenant_dir = self._get_tenant_directory(
            tenant_id
        )
        tenant_dir.mkdir(
            parents=True,
            exist_ok=True
        )
        stored_filename = (
            f"{uuid4().hex}{document.extension}"
        )
        file_path = tenant_dir / stored_filename
        with file_path.open("xb") as file:
            try:
                file.write(document.file_content)
            except Exception:
                file.close()
                file_path.unlink(missing_ok=True)
                raise
        return str(file_path)
    # 4. DELETE TENANT DOCUMENT

    def delete_document(
        self,
        tenant_id: int,
        file_path: str
    ) -> None:
        tenant_dir = self._get_tenant_directory(
            tenant_id
        ).resolve()
        stored_file = Path(file_path)
        if stored_file.is_symlink():
            raise ValueError("Invalid document path")
        resolved_file = stored_file.resolve()
        if resolved_file.parent != tenant_dir:
            raise ValueError(
                "Document does not belong to this tenant"
            )
        resolved_file.unlink(missing_ok=True)
