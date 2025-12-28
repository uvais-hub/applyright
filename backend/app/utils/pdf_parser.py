"""PDF text extraction utilities using PyPDF2."""

from io import BytesIO

from fastapi import HTTPException, status
from pypdf import PdfReader


def extract_text_from_pdf_bytes(file_bytes: bytes) -> str:
    """
    Extract text content from a PDF file.

    Args:
        file_bytes: Raw bytes of the PDF file

    Returns:
        Extracted text content from all pages

    Raises:
        HTTPException: If PDF parsing fails
    """
    try:
        pdf_file = BytesIO(file_bytes)
        reader = PdfReader(pdf_file)

        # Check if PDF is encrypted
        if reader.is_encrypted:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Encrypted PDF files are not supported. Please upload an unencrypted PDF.",
            )

        # Check if PDF has any pages
        if len(reader.pages) == 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="PDF file has no pages",
            )

        # Extract text from all pages
        text_parts = []
        for page in reader.pages:
            try:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            except Exception as e:
                # Skip pages that fail to extract, but continue with others
                continue

        extracted_text = "\n".join(text_parts).strip()

        # Check if we got any meaningful text
        if not extracted_text or len(extracted_text) < 10:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not extract text from PDF. The file may be image-based or corrupted.",
            )

        return extracted_text

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to parse PDF file: {str(e)}",
        )


def get_pdf_page_count(file_bytes: bytes) -> int:
    """
    Get the number of pages in a PDF file.

    Args:
        file_bytes: Raw bytes of the PDF file

    Returns:
        Number of pages in the PDF

    Raises:
        HTTPException: If PDF parsing fails
    """
    try:
        pdf_file = BytesIO(file_bytes)
        reader = PdfReader(pdf_file)
        return len(reader.pages)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to read PDF file: {str(e)}",
        )
