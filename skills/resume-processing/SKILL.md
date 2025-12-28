# Resume Processing Skill

## Purpose
Parse, process, and generate resume files (PDF) with proper text extraction and formatting.

## Core Principles
1. **Text extraction**: Reliable PDF to text conversion
2. **ATS compatibility**: Keep formatting simple and parseable
3. **File validation**: Validate file types and sizes
4. **Secure handling**: Sanitize inputs, handle files safely
5. **Error recovery**: Handle corrupted or malformed files

## PDF Text Extraction

```python
# utils/pdf_parser.py
import PyPDF2
from io import BytesIO
from typing import Optional

class PDFParseError(Exception):
    """Raised when PDF parsing fails."""
    pass

async def extract_text_from_pdf(file: UploadFile) -> str:
    """
    Extract text content from a PDF file.

    Args:
        file: Uploaded file object

    Returns:
        Extracted text content

    Raises:
        PDFParseError: If PDF parsing fails
    """
    try:
        # Read file content
        content = await file.read()
        pdf_file = BytesIO(content)

        # Create PDF reader
        pdf_reader = PyPDF2.PdfReader(pdf_file)

        # Extract text from all pages
        text_parts = []
        for page in pdf_reader.pages:
            try:
                page_text = page.extract_text()
                if page_text.strip():
                    text_parts.append(page_text)
            except Exception as e:
                # Skip pages that fail, continue with others
                continue

        if not text_parts:
            raise PDFParseError("No text could be extracted from PDF")

        full_text = "\n\n".join(text_parts)

        # Clean up the text
        full_text = clean_extracted_text(full_text)

        return full_text

    except PyPDF2.PdfReadError as e:
        raise PDFParseError(f"Invalid or corrupted PDF file: {str(e)}")
    except Exception as e:
        raise PDFParseError(f"Failed to parse PDF: {str(e)}")

def clean_extracted_text(text: str) -> str:
    """
    Clean up extracted text from PDF.

    - Remove excessive whitespace
    - Fix common OCR issues
    - Normalize line breaks
    """
    import re

    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)

    # Fix line breaks within sentences
    text = re.sub(r'(?<=[a-z])\n(?=[a-z])', ' ', text)

    # Normalize multiple newlines
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()

async def extract_resume_sections(text: str) -> dict:
    """
    Parse resume text into structured sections.

    Args:
        text: Raw resume text

    Returns:
        Dictionary with resume sections
    """
    import re

    sections = {
        "contact": "",
        "summary": "",
        "experience": "",
        "education": "",
        "skills": ""
    }

    # Simple section detection (can be enhanced with AI)
    patterns = {
        "contact": r"(?:contact|personal information)",
        "summary": r"(?:summary|objective|profile)",
        "experience": r"(?:experience|employment|work history)",
        "education": r"(?:education|academic)",
        "skills": r"(?:skills|competencies|technologies)"
    }

    # Implementation would parse and categorize sections
    # This is a simplified version

    return sections
```

## File Validation

```python
# utils/file_validator.py
from fastapi import UploadFile, HTTPException
import os

ALLOWED_EXTENSIONS = {".pdf"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

async def validate_resume_file(file: UploadFile) -> None:
    """
    Validate uploaded resume file.

    Args:
        file: Uploaded file object

    Raises:
        HTTPException: If validation fails
    """
    # Check file extension
    _, ext = os.path.splitext(file.filename or "")
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Only {', '.join(ALLOWED_EXTENSIONS)} are allowed."
        )

    # Check file size
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB."
        )

    if file_size == 0:
        raise HTTPException(
            status_code=400,
            detail="Empty file."
        )
```

## PDF Generation

```python
# utils/pdf_generator.py
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from io import BytesIO

class PDFGenerator:
    """Generate PDF resumes from text content."""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Setup custom styles for resume sections."""
        self.styles.add(ParagraphStyle(
            name='ResumeTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=12,
            alignment=TA_CENTER,
            textColor='#2C3E50'
        ))

        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=6,
            spaceBefore=12,
            textColor='#34495E'
        ))

        self.styles.add(ParagraphStyle(
            name='BodyText',
            parent=self.styles['BodyText'],
            fontSize=10,
            spaceAfter=6,
            leading=14
        ))

    def generate_resume_pdf(self, content: str, title: str = "Resume") -> BytesIO:
        """
        Generate a PDF from resume content.

        Args:
            content: Resume text content
            title: Document title

        Returns:
            PDF file as BytesIO object
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=LETTER,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )

        # Build story (document elements)
        story = []
        story.append(Paragraph(title, self.styles['ResumeTitle']))
        story.append(Spacer(1, 0.25*inch))

        # Parse content into sections
        # For simplicity, just using Preformatted for now
        # In production, would parse markdown or structured format
        lines = content.split('\n')
        for line in lines:
            if line.strip():
                if line.isupper() and len(line) < 50:
                    # Likely a section header
                    story.append(Paragraph(line, self.styles['SectionHeader']))
                else:
                    story.append(Paragraph(line, self.styles['BodyText']))

        doc.build(story)
        buffer.seek(0)
        return buffer

pdf_generator = PDFGenerator()
```

## File Storage

```python
# services/file_service.py
import os
import uuid
from datetime import datetime
from pathlib import Path
from fastapi import UploadFile

class FileService:
    """Handle file storage and management."""

    def __init__(self, upload_dir: str = "uploads"):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(exist_ok=True)

        # Create subdirectories
        (self.upload_dir / "resumes").mkdir(exist_ok=True)
        (self.upload_dir / "generated").mkdir(exist_ok=True)

    async def save_upload(self, file: UploadFile, subdirectory: str = "resumes") -> str:
        """
        Save uploaded file to disk.

        Args:
            file: Uploaded file
            subdirectory: Subdirectory within uploads

        Returns:
            Path to saved file
        """
        # Generate unique filename
        ext = os.path.splitext(file.filename or "")[1]
        filename = f"{uuid.uuid4()}{ext}"
        file_path = self.upload_dir / subdirectory / filename

        # Save file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        return str(file_path)

    async def save_generated_resume(self, content: str, title: str) -> str:
        """
        Save generated resume PDF.

        Args:
            content: Resume content
            title: Resume title

        Returns:
            Path to saved PDF
        """
        from app.utils.pdf_generator import pdf_generator

        filename = f"{uuid.uuid4()}.pdf"
        file_path = self.upload_dir / "generated" / filename

        pdf_buffer = pdf_generator.generate_resume_pdf(content, title)

        with open(file_path, "wb") as f:
            f.write(pdf_buffer.read())

        return str(file_path)

    def delete_file(self, file_path: str) -> bool:
        """Delete a file from storage."""
        try:
            Path(file_path).unlink()
            return True
        except FileNotFoundError:
            return False

file_service = FileService()
```

## Router Integration

```python
# routers/resumes.py (excerpts)
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.dependencies import get_current_user
from app.utils.file_validator import validate_resume_file
from app.utils.pdf_parser import extract_text_from_pdf
from app.services.file_service import file_service

@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Upload and parse a resume file."""
    # Validate file
    await validate_resume_file(file)

    # Save file
    file_path = await file_service.save_upload(file)

    # Extract text
    text = await extract_text_from_pdf(file)

    return {
        "file_path": file_path,
        "text": text,
        "message": "Resume uploaded successfully"
    }
```

## Dependencies

```txt
# Add to requirements.txt
PyPDF2==3.0.1
reportlab==4.0.7
Pillow==10.1.0
```

## Best Practices
- Always validate file types and sizes
- Use unique filenames to prevent collisions
- Clean up temporary files
- Handle encoding issues gracefully
- Set reasonable file size limits
- Sanitize extracted text
- Use async I/O for file operations
- Implement proper error handling
- Log parsing failures for debugging
- Consider OCR for image-based PDFs (future enhancement)
