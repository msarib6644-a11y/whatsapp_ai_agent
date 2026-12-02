from io import BytesIO
from pathlib import Path
from pypdf import PdfReader
from docx import Document

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".docx"
}


def extract_text(
    file_content: bytes,
    extension: str
) -> str:
    extension = extension.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported document format")

    extracted_text = ""
    # PDF extraction
    if extension == ".pdf":

        reader = PdfReader(
            BytesIO(file_content)
        )
        if reader.is_encrypted:
            raise ValueError(
                "Password-protected PDFs are not supported"
            )
        extracted_text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )
        # TXT extraction
    elif extension == ".txt":
        try:
            extracted_text = file_content.decode("utf-8-sig")

        except UnicodeDecodeError:
            raise ValueError(
                "TXT file must use UTF-8 encoding"
            )
        # DOCX extraction
    elif extension == ".docx":
        document = Document(
            BytesIO(file_content)
        )
        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]
        extracted_text = "\n".join(paragraphs)

        # Also extract text from document tables.
        table_text = []

        for table in document.tables:
            for row in table.rows:
                table_text.append(
                    " | ".join(
                        cell.text.strip()
                        for cell in row.cells
                    )
                )
        if table_text:
            extracted_text += "\n" + "\n".join(table_text)
    extracted_text = extracted_text.strip()
    if not extracted_text:
        raise ValueError(
            "No readable text found in the document"
        )
    return extracted_text
