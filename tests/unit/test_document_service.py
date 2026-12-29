from pathlib import Path
from io import BytesIO
import pytest

from docx import Document
from fastapi import HTTPException
from app.services.shared.document_service import (
    DocumentService,
    MAX_FILE_SIZE
)
# REUSABLE DOCUMENT SERVICE


@pytest.fixture
def document_service(tmp_path):
    return DocumentService(tmp_path)
# TEST 1: TXT DOCUMENT EXTRACTION


def test_prepare_txt_document(document_service):
    document = document_service.prepare_document(
        "Support Guide",
        "support.txt",
        b"Welcome to our customer support service."
    )
    assert document.title == "Support Guide"
    assert document.original_filename == "support.txt"
    assert document.content_text == (
        "Welcome to our customer support service."
    )
# TEST 2: DOCX DOCUMENT EXTRACTION


def test_prepare_docx_document(document_service):
    word_document = Document()
    word_document.add_paragraph(
        "Customer support information."
    )
    buffer = BytesIO()
    word_document.save(buffer)
    document = document_service.prepare_document(
        "Support Guide",
        "support.docx",
        buffer.getvalue()
    )
    assert "Customer support information." in (
        document.content_text
    )
# TEST 3: SAFE FILENAME NORMALIZATION


def test_filename_normalization(document_service):
    document = document_service.prepare_document(
        "Support Guide",
        r"..\folder\support.txt",
        b"Customer support information."
    )
    assert document.original_filename == "support.txt"
# TEST 4: INVALID DOCUMENT VALIDATION


@pytest.mark.parametrize(
    "title, filename, content, expected_status",
    [
        (
            "Support Guide",
            "program.exe",
            b"Invalid file",
            400
        ),
        (
            "Support Guide",
            "empty.txt",
            b"",
            400
        ),
        (
            "Support Guide",
            "blank.txt",
            b"   ",
            400
        ),
        (
            "Support Guide",
            "broken.pdf",
            b"Invalid PDF content",
            400
        ),
        (
            "A" * 256,
            "support.txt",
            b"Valid text",
            422
        )
    ]
)
def test_invalid_documents(
    document_service,
    title,
    filename,
    content,
    expected_status
):
    with pytest.raises(HTTPException) as error:
        document_service.prepare_document(
            title,
            filename,
            content
        )
    assert error.value.status_code == expected_status
# TEST 5: FILE SIZE LIMIT


def test_oversized_document(document_service):
    oversized_content = b"A" * (MAX_FILE_SIZE + 1)
    with pytest.raises(HTTPException) as error:
        document_service.prepare_document(
            "Large Document",
            "large.txt",
            oversized_content
        )
    assert error.value.status_code == 413
# TEST 6: TENANT-SPECIFIC FILE STORAGE


def test_save_document(document_service, tmp_path):
    document = document_service.prepare_document(
        "Support Guide",
        "support.txt",
        b"Customer support information."
    )
    first_path = Path(
        document_service.save_document(101, document)
    )
    second_path = Path(
        document_service.save_document(101, document)
    )
    assert first_path.exists()
    assert second_path.exists()
    assert first_path != second_path
    assert first_path.parent.resolve() == (
        tmp_path / "101"
    ).resolve()
    assert first_path.read_bytes() == (
        b"Customer support information."
    )
# TEST 7: DELETE DOCUMENT


def test_delete_document(document_service):
    document = document_service.prepare_document(
        "Support Guide",
        "support.txt",
        b"Customer support information."
    )
    file_path = document_service.save_document(
        101,
        document
    )
    assert Path(file_path).exists()
    document_service.delete_document(
        101,
        str(file_path)
    )
    assert not Path(file_path).exists()
# TEST 8: PREVENT CROSS-TENANT FILE DELETION


def test_cross_tenant_file_deletion(document_service):
    document = document_service.prepare_document(
        "Support Guide",
        "support.txt",
        b"Customer support information."
    )
    file_path = document_service.save_document(
        101,
        document
    )
    with pytest.raises(ValueError):
        document_service.delete_document(
            202,
            str(file_path)
        )
    assert Path(file_path).exists()
# TEST 9: PREVENT DELETION OUTSIDE TENANT DIRECTORY


def test_external_file_deletion(
    document_service,
    tmp_path
):
    outside_file = tmp_path / "external.txt"
    outside_file.write_text(
        "Protected file",
        encoding="utf-8"
    )
    with pytest.raises(ValueError):
        document_service.delete_document(
            101,
            str(outside_file)
        )
    assert outside_file.exists()
