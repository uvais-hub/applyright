name: "MVP Feature 4: Resume PDF Generation and Download"
description: |

## Purpose
Generate downloadable PDF files from optimized resume content.

## Goal
Allow users to download their AI-optimized resumes as professionally formatted PDFs.

## Why
- **Business value**: Delivers final product to users
- **Integration**: Completes the resume generation workflow
- **Problems solved**: Converts text content to shareable PDF format

## What
PDF generation with:
- ReportLab for PDF creation
- Professional resume formatting
- Download endpoint
- File caching (optional)
- Multiple format options (optional for MVP)

### Success Criteria
- [ ] Users can download optimized resumes as PDF
- [ ] PDFs are properly formatted
- [ ] PDFs are ATS-friendly (simple formatting)
- [ ] Download works for all resume content
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ
- skill: skills/resume-processing/SKILL.md
  why: PDF generation patterns, ReportLab usage

- url: https://reportlab.com/docs/
  why: ReportLab documentation

- url: https://docs.reportlab.com/reportlab/userguide/chapter2_paragraphs/
  why: Paragraph and flowable types

- file: PRPs/03-mvp-ai-generation.md
  why: Resume model with optimized_content
```

### Current Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   └── resume.py              # Has Resume with optimized_content
│   │   ├── routers/
│   │   │   └── resumes.py             # Has upload, generate endpoints
│   │   ├── services/
│   │   │   └── resume_service.py      # Has resume operations
│   │   ├── utils/
│   │   │   └── pdf_parser.py          # Has PDF reading
│   │   │   └── pdf_generator.py       # NEW: PDF writing
│   │   └── core/
│   │       └── file_service.py        # NEW: File management
│   └── generated/                     # NEW: Generated PDF storage
│       └── .gitkeep
```

### Desired Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── utils/
│   │   │   └── pdf_generator.py       # NEW: PDF generation
│   │   ├── services/
│   │   │   └── file_service.py        # NEW: File storage service
│   │   └── routers/
│   │       └── resumes.py             # Add download endpoint
│   ├── generated/                     # NEW: Generated PDFs directory
│   │   └── .gitkeep
│   └── tests/
│       └── test_pdf_generator.py      # NEW: PDF generation tests
```

### Known Gotchas & Library Quirks
```python
# CRITICAL: ReportLab coordinates start from bottom-left, not top-left
# CRITICAL: Text must be wrapped in Paragraph/Preformatted objects
# CRITICAL: Long text needs proper wrapping to avoid overflow
# CRITICAL: Fonts must be registered before use
# CRITICAL: PDFs should be ATS-friendly (avoid complex layouts)
# CRITICAL: Use BytesIO for in-memory PDF generation
# CRITICAL: Set appropriate page margins
# CRITICAL: Handle special characters in text
```

## Implementation Blueprint

### Data models and structure

```python
# No new models needed - use existing Resume model
# Resume.optimized_content contains the text to convert

# schemas/resume.py - Add if needed
class ResumeDownloadResponse:
    message: str
    filename: str
    content_type: str = "application/pdf"
```

### List of tasks

```yaml
Task 1: Create PDF Generator Utility
CREATE backend/app/utils/pdf_generator.py:
  - PATTERN: See skills/resume-processing/SKILL.md
  - PDFGenerator class
  - __init__: Setup styles, fonts
  - _setup_custom_styles() - Define resume styles
  - generate_resume_pdf(content, title) -> BytesIO
  - Parse content into sections (headers, body)
  - Build document with flowables
  - Return BytesIO buffer
  - Handle errors gracefully

Task 2: Create File Service
CREATE backend/app/services/file_service.py:
  - FileService class
  - __init__: Setup directories
  - save_generated_pdf(buffer, filename) -> str
  - get_file_path(file_id) -> str
  - delete_file(file_path) -> bool
  - generate_filename(resume_id, title) -> str
  - Create directories if they don't exist

Task 3: Update Resume Service
UPDATE backend/app/services/resume_service.py:
  - add generate_resume_pdf() method
  - Takes resume_id, user_id
  - Fetches resume with optimized_content
  - Calls pdf_generator
  - Saves to file service
  - Returns file path
  - Caches generated PDFs (optional)

Task 4: Add Download Endpoint
UPDATE backend/app/routers/resumes.py:
  - Add GET /resumes/{id}/download endpoint
  - Requires authentication
  - Generates PDF on-the-fly or returns cached
  - Returns FileResponse with proper headers
  - Handles missing optimized_content
  - Handles generation errors

Task 5: Create Generated Directory
CREATE backend/generated/.gitkeep:
  - Directory for generated PDFs
  - Add to .gitignore (keep .gitkeep)

UPDATE .gitignore:
  - Add generated/ (except .gitkeep)

Task 6: Create Tests
CREATE backend/tests/test_pdf_generator.py:
  - Test PDF generation with sample content
  - Test PDF is valid format
  - Test text content appears in PDF
  - Test special characters handled
  - Test long text wrapping
  - Test error handling

UPDATE backend/tests/test_resumes.py:
  - Test download endpoint
  - Test download requires auth
  - Test download non-existent resume
  - Test download other user's resume fails
  - Test download without optimized_content fails

Task 7: Update File Size Tracking (Optional)
UPDATE backend/app/models/resume.py:
  - Add generated_file_path field
  - Track where we saved the PDF

Task 8: Add Preview Endpoint (Optional)
UPDATE backend/app/routers/resumes.py:
  - Add GET /resumes/{id}/preview
  - Return text preview of optimized content
```

### Per task pseudocode

```python
# Task 1: PDF Generator
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from io import BytesIO

class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        # Title style
        self.styles.add(ParagraphStyle(
            name='ResumeTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=12,
            alignment=TA_CENTER,
            textColor='#2C3E50'
        ))

        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=6,
            spaceBefore=12,
            textColor='#34495E'
        ))

        # Body text
        self.styles.add(ParagraphStyle(
            name='BodyText',
            parent=self.styles['BodyText'],
            fontSize=10,
            spaceAfter=6,
            leading=14
        ))

    def generate_resume_pdf(self, content: str, title: str = "Resume") -> BytesIO:
        """Generate PDF from resume content."""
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

        # Parse and add content
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Detect headers (all caps, short)
            if line.isupper() and len(line) < 50:
                story.append(Paragraph(line, self.styles['SectionHeader']))
            else:
                story.append(Paragraph(line, self.styles['BodyText']))

        doc.build(story)
        buffer.seek(0)
        return buffer

pdf_generator = PDFGenerator()

# Task 2: File Service
import os
import uuid
from pathlib import Path

class FileService:
    def __init__(self, output_dir: str = "generated"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    async def save_generated_pdf(self, buffer: BytesIO, filename: str) -> str:
        """Save generated PDF to disk."""
        file_path = self.output_dir / filename

        with open(file_path, "wb") as f:
            f.write(buffer.read())

        return str(file_path)

    def generate_filename(self, resume_id: int, title: str) -> str:
        """Generate unique filename for resume."""
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        return f"{resume_id}_{safe_title}_{uuid.uuid4().hex[:8]}.pdf"

file_service = FileService()

# Task 3: Resume service update
async def generate_resume_pdf(db: Session, resume_id: int, user_id: int) -> tuple[BytesIO, str]:
    """Generate PDF for resume."""
    # Get resume
    resume = get_resume(db, resume_id, user_id)
    if not resume:
        raise ValueError("Resume not found")

    if not resume.optimized_content:
        raise ValueError("No optimized content available. Please generate an optimized resume first.")

    # Generate PDF
    buffer = pdf_generator.generate_resume_pdf(
        content=resume.optimized_content,
        title=resume.title
    )

    # Save to disk
    filename = file_service.generate_filename(resume.id, resume.title)
    file_path = await file_service.save_generated_pdf(buffer, filename)

    return buffer, filename

# Task 4: Download endpoint
from fastapi.responses import FileResponse

@router.get("/{resume_id}/download")
async def download_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Download resume as PDF."""
    try:
        # Generate PDF
        buffer, filename = await resume_service.generate_resume_pdf(
            db=db,
            resume_id=resume_id,
            user_id=current_user.id
        )

        # Return file
        buffer.seek(0)
        return Response(
            content=buffer.read(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

### Integration Points
```yaml
STORAGE:
  - Create backend/generated/ directory
  - Store generated PDFs here
  - Add to .gitignore

ROUTES:
  - GET /api/v1/resumes/{id}/download
    - Returns PDF file
    - Headers: Content-Disposition

MODELS:
  - Resume.optimized_content is source
  - Optional: Resume.generated_file_path for caching
```

## Validation Loop

### Level 1: Syntax & Style
```bash
cd backend
ruff check app/ --fix
mypy app/
```

### Level 2: Unit Tests
```python
# backend/tests/test_pdf_generator.py
import pytest
from io import BytesIO
from app.utils.pdf_generator import pdf_generator

def test_generate_pdf_success():
    """Test successful PDF generation."""
    content = """
JOHN DOE
Software Engineer

EXPERIENCE
Senior Developer at Tech Corp - 2020 to Present
- Led team of 5 developers
- Built scalable APIs

Junior Developer at StartupInc - 2018 to 2020
- Developed web applications
""".strip()

    buffer = pdf_generator.generate_resume_pdf(content, "John Doe Resume")

    assert isinstance(buffer, BytesIO)
    assert len(buffer.read()) > 0

def test_pdf_has_content():
    """Test PDF contains the content."""
    content = "TEST CONTENT HERE"
    buffer = pdf_generator.generate_resume_pdf(content, "Test")

    # Read PDF and verify content
    buffer.seek(0)
    pdf_data = buffer.read()
    assert b"TEST CONTENT" in pdf_data

def test_pdf_handles_special_chars():
    """Test PDF handles special characters."""
    content = "Test with émojis Ñ and spëcial çharacters"
    buffer = pdf_generator.generate_resume_pdf(content, "Test")
    assert len(buffer.read()) > 0

def test_pdf_handles_long_text():
    """Test PDF handles long text with wrapping."""
    content = "A" * 10000  # Very long text
    buffer = pdf_generator.generate_resume_pdf(content, "Long Text")
    assert len(buffer.read()) > 0

# backend/tests/test_resumes.py (additions)
def test_download_resume_success(client, db):
    """Test successful resume download."""
    # Upload resume, generate optimized version, then download

def test_download_nonexistent_resume(client, db):
    """Test download non-existent resume fails."""

def test_download_other_user_resume_fails(client, db):
    """Test downloading other user's resume fails."""

def test_download_without_optimized_content_fails(client, db):
    """Test download without optimized content fails."""
```

```bash
cd backend
pytest tests/test_pdf_generator.py tests/test_resumes.py -v
```

### Level 3: Integration Test
```bash
# Start server
cd backend
uvicorn app.main:app --reload

# Download resume
curl -O -J http://localhost:8000/api/v1/resumes/1/download \
  -H "Authorization: Bearer YOUR_TOKEN"

# Expected: Downloads resume.pdf file

# Verify PDF can be opened
# On macOS: open resume.pdf
# On Linux: xdg-open resume.pdf
# On Windows: start resume.pdf

# Check PDF validity
file resume.pdf
# Expected: PDF document, version 1.4 or similar
```

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] No linting errors: `ruff check app/`
- [ ] No type errors: `mypy app/`
- [ ] PDFs are generated successfully
- [ ] PDFs contain resume content
- [ ] PDFs can be opened in viewers
- [ ] Download endpoint works
- [ ] Download requires authentication
- [ ] Users can only download their own resumes
- [ ] PDFs are ATS-friendly (simple formatting)
- [ ] Special characters handled correctly

---

## Anti-Patterns to Avoid
- ❌ Don't use complex layouts - keep ATS-friendly
- ❌ Don't forget to seek(0) on BytesIO before reading
- ❌ Don't hardcode paths - use Path for cross-platform
- ❌ Don't store PDFs in database - use filesystem
- ❌ Don't allow downloading other users' resumes
- ❌ Don't skip error handling for PDF generation
- ❌ Don't use unregistered fonts - stick to standard fonts
- ❌ Don't forget Content-Disposition header for downloads

## Confidence Score: 9/10

High confidence due to:
- ReportLab is well-documented
- Simple file generation pattern
- Clear requirements
- Standard FastAPI file response

Minor uncertainty on:
- Exact formatting preferences (can iterate)
- ATS optimization specifics (can improve later)
