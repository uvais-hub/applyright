"""File validation utilities for resume uploads."""

from fastapi import HTTPException, status
from pydantic import BaseModel

from app.core.config import settings


class FileValidationResult(BaseModel):
    """Result of file validation."""

    is_valid: bool
    error_message: str | None = None


def validate_file_extension(filename: str) -> FileValidationResult:
    """
    Validate that the file has a .pdf extension.

    Args:
        filename: Name of the uploaded file

    Returns:
        FileValidationResult indicating validity

    Raises:
        HTTPException: If file extension is invalid
    """
    if not filename:
        return FileValidationResult(
            is_valid=False, error_message="No filename provided"
        )

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid file type. Only PDF files are allowed. Got: {filename}",
        )

    return FileValidationResult(is_valid=True)


def validate_file_size(file_size: int) -> FileValidationResult:
    """
    Validate that the file size is within allowed limits.

    Args:
        file_size: Size of the file in bytes

    Returns:
        FileValidationResult indicating validity

    Raises:
        HTTPException: If file size exceeds limit
    """
    if file_size <= 0:
        return FileValidationResult(
            is_valid=False, error_message="File is empty"
        )

    max_size_bytes = settings.MAX_FILE_SIZE

    if file_size > max_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE / 1024 / 1024:.0f}MB",
        )

    return FileValidationResult(is_valid=True)


def get_safe_filename(filename: str) -> str:
    """
    Generate a safe filename by removing or replacing special characters.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename safe for filesystem storage
    """
    if not filename:
        return "resume.pdf"

    # Get the base name without extension
    name_without_ext = filename.rsplit(".", 1)[0] if "." in filename else filename

    # Remove or replace special characters that could be problematic
    # Keep only alphanumeric, spaces, hyphens, and underscores
    safe_chars = []
    for char in name_without_ext:
        if char.isalnum() or char in (" ", "-", "_"):
            safe_chars.append(char)
        else:
            safe_chars.append("_")

    safe_name = "".join(safe_chars).strip()

    # Limit length
    if len(safe_name) > 200:
        safe_name = safe_name[:200]

    # Ensure it's not empty
    if not safe_name:
        safe_name = "resume"

    return f"{safe_name}.pdf"
