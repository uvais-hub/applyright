name: "MVP Feature 2: Resume Upload and PDF Parsing"
description: |

## Purpose
Implement resume upload functionality with PDF text extraction and storage.

## Goal
Enable users to upload resume PDFs, extract text content, and store in database.

## Why
- **Business value**: Core input for resume optimization feature
- **Integration**: Required for AI processing
- **Problems solved**: Converts PDF resumes to processable text

## What
PDF upload and parsing with:
- File upload endpoint (PDF only)
- PDF text extraction using PyPDF2
- File validation (type, size)
- Resume storage in database
- File metadata tracking

### Success Criteria
- [ ] Users can upload PDF resumes
- [ ] PDF text is extracted correctly
- [ ] File size and type validation works
- [ ] Resume records are stored in database
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ
- skill: skills/backend/SKILL.md
  why: FastAPI file upload patterns, service layer

- skill: skills/resume-processing/SKILL.md
  why: PDF parsing patterns, file validation

- url: https://fastapi.tiangolo.com/tutorial/request-files/
  why: FastAPI file upload handling

- url: https://pypdf2.readthedocs.io/en/latest/
  why: PyPDF2 text extraction API

- file: PRPs/01-mvp-authentication.md
  why: Follow same patterns for routers, services, tests
```

### Current Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   └── user.py              # Existing User model
│   │   ├── schemas/
│   │   │   └── user.py              # Existing user schemas
│   │   ├── routers/
│   │   │   └── auth.py              # Existing auth router
│   │   ├── services/
│   │   │   └── user_service.py      # Existing user service
│   │   ├── utils/                   # Need to create
│   │   │   └── pdf_parser.py        # PDF parsing utilities
│   │   └── core/
│   │       └── deps.py              # Has get_current_user
│   └── tests/
│       └── test_auth.py             # Existing auth tests
```

### Desired Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   ├── __init__.py          # Update to include Resume
│   │   │   ├── user.py              # Existing
│   │   │   └── resume.py            # NEW: Resume model
│   │   ├── schemas/
│   │   │   ├── __init__.py          # Update to include resume schemas
│   │   │   ├── user.py              # Existing
│   │   │   └── resume.py            # NEW: Resume schemas
│   │   ├── routers/
│   │   │   ├── __init__.py          # Update to include resumes router
│   │   │   ├── auth.py              # Existing
│   │   │   └── resumes.py           # NEW: Resumes router
│   │   ├── services/
│   │   │   ├── __init__.py          # Update to include resume service
│   │   │   ├── user_service.py      # Existing
│   │   │   └── resume_service.py    # NEW: Resume service
│   │   ├── utils/
│   │   │   ├── __init__.py          # NEW
│   │   │   ├── file_validator.py    # NEW: File validation
│   │   │   └── pdf_parser.py        # NEW: PDF text extraction
│   │   └── core/
│   │       └── config.py            # Already has file size limits
│   ├── tests/
│   │   ├── conftest.py              # Existing
│   │   ├── test_auth.py             # Existing
│   │   └── test_resumes.py          # NEW: Resume tests
│   └── uploads/                     # NEW: File storage directory
│       └── .gitkeep
```

### Known Gotchas & Library Quirks
```python
# CRITICAL: FastAPI UploadFile must be awaited for file.read()
# CRITICAL: PyPDF2 may return empty strings for some PDFs (image-based)
# CRITICAL: File size must be checked BEFORE reading entire file
# CRITICAL: Resume files belong to users - always use current_user.id
# CRITICAL: Always seek(0) after reading file position
# CRITICAL: Use BytesIO for in-memory file handling
# CRITICAL: Clean up temporary files after processing
# CRITICAL: Resume model should have foreign key to User
```

## Implementation Blueprint

### Data models and structure

```python
# models/resume.py - SQLAlchemy ORM
class Resume(Base):
    id: int (PK)
    user_id: int (FK -> users.id)
    title: str
    original_content: str (text)      # Extracted from uploaded PDF
    original_file_path: str | None    # Where we stored the file
    file_name: str                    # Original filename
    file_size: int
    created_at: datetime
    updated_at: datetime

# schemas/resume.py - Pydantic schemas
class ResumeBase: title
class ResumeCreate: title
class ResumeResponse: id, user_id, title, original_content, created_at
class ResumeUploadResponse: ResumeResponse + file_name, file_size
```

### List of tasks

```yaml
Task 1: Create Resume Database Model
CREATE backend/app/models/resume.py:
  - PATTERN: Follow User model structure
  - Add foreign key to users table
  - Include original_content (Text type for long content)
  - Include file metadata fields
  - Add __repr__ method

UPDATE backend/app/models/__init__.py:
  - Import Resume model

Task 2: Create Resume Pydantic Schemas
CREATE backend/app/schemas/resume.py:
  - PATTERN: Follow user schema patterns
  - ResumeBase with title field
  - ResumeCreate extending ResumeBase
  - ResumeResponse with all display fields
  - Use .model_dump() pattern (Pydantic v2)

UPDATE backend/app/schemas/__init__.py:
  - Import resume schemas

Task 3: Create File Validation Utilities
CREATE backend/app/utils/__init__.py:
  - Package init file

CREATE backend/app/utils/file_validator.py:
  - PATTERN: Validation before processing
  - validate_file_extension() - Check .pdf only
  - validate_file_size() - Check against MAX_FILE_SIZE
  - get_safe_filename() - Sanitize filenames
  - Raise HTTPException with proper status codes

Task 4: Create PDF Parser Utilities
CREATE backend/app/utils/pdf_parser.py:
  - PATTERN: See skills/resume-processing/SKILL.md
  - extract_text_from_pdf(file: UploadFile) -> str
  - clean_extracted_text(text: str) -> str
  - Handle PyPDF2.PdfReadError gracefully
  - Return meaningful error messages

Task 5: Create Resume Service Layer
CREATE backend/app/services/resume_service.py:
  - PATTERN: Follow user_service.py structure
  - create_resume_from_file(db, file, user_id) -> Resume
  - get_resume(db, resume_id, user_id) -> Resume | None
  - get_user_resumes(db, user_id, skip, limit) -> List[Resume]
  - delete_resume(db, resume_id, user_id) -> bool
  - Always validate user ownership

Task 6: Create Resumes Router
CREATE backend/app/routers/resumes.py:
  - PATTERN: Follow auth.py router structure
  - POST /resumes/upload - Upload resume PDF
  - GET /resumes - List user's resumes
  - GET /resumes/{id} - Get specific resume
  - DELETE /resumes/{id} - Delete resume
  - All routes require get_current_user
  - Use Depends for file validation

Task 7: Create Uploads Directory
CREATE backend/uploads/.gitkeep:
  - Directory for storing uploaded files
  - Add to .gitignore

UPDATE .gitignore:
  - Add uploads/ directory (except .gitkeep)

Task 8: Update Main App
UPDATE backend/app/main.py:
  - Import resumes router
  - Include router with prefix /api/v1

Task 9: Create Tests
CREATE backend/tests/test_resumes.py:
  - PATTERN: Follow test_auth.py structure
  - Test upload with valid PDF (use fixture file)
  - Test upload with invalid file type (should fail)
  - Test upload with oversized file (should fail)
  - Test list resumes returns only user's resumes
  - Test get resume by ID
  - Test get resume from another user (should fail)
  - Test delete resume
  - Mock PDF content for testing

Task 10: Create Test Fixture Files
CREATE backend/tests/fixtures/sample.pdf:
  - Create a minimal valid PDF for testing
  - Can use PyPDF2 to generate programmatically
```

### Per task pseudocode

```python
# Task 3: File validation
from fastapi import UploadFile, HTTPException

ALLOWED_EXTENSIONS = {".pdf"}

async def validate_resume_file(file: UploadFile) -> None:
    # Check extension first (fast check)
    _, ext = os.path.splitext(file.filename or "")
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Only PDF files are allowed."
        )

    # Check file size BEFORE reading
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)  # CRITICAL: Reset position

    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum is {settings.MAX_FILE_SIZE // (1024*1024)}MB."
        )

# Task 4: PDF parser
from PyPDF2 import PdfReader
from io import BytesIO

class PDFParseError(Exception):
    pass

async def extract_text_from_pdf(file: UploadFile) -> str:
    # PATTERN: Read content into memory
    content = await file.read()
    pdf_file = BytesIO(content)

    try:
        reader = PdfReader(pdf_file)
        text_parts = []

        for page in reader.pages:
            try:
                page_text = page.extract_text()
                if page_text and page_text.strip():
                    text_parts.append(page_text)
            except Exception:
                continue  # Skip problematic pages

        if not text_parts:
            raise PDFParseError("No text could be extracted from PDF")

        return "\n\n".join(text_parts)

    except Exception as e:
        raise PDFParseError(f"Failed to parse PDF: {str(e)}")

# Task 5: Resume service
from app.utils.pdf_parser import extract_text_from_pdf, PDFParseError

async def create_resume_from_file(
    db: Session,
    file: UploadFile,
    user_id: int,
    title: str | None = None
) -> Resume:
    # Extract text from PDF
    try:
        content = await extract_text_from_pdf(file)
    except PDFParseError as e:
        raise ValueError(str(e))

    # Use filename as title if not provided
    if not title:
        title = os.path.splitext(file.filename or "Resume")[0]

    # Save file to disk
    file_path = await save_uploaded_file(file)

    # Create database record
    db_resume = Resume(
        user_id=user_id,
        title=title,
        original_content=content,
        file_name=file.filename or "resume.pdf",
        file_size=file.file.tell(),
        original_file_path=file_path
    )

    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)

    return db_resume

# Task 6: Resumes router
@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    title: str | None = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload a resume PDF file."""
    # Validate file
    await validate_resume_file(file)

    # Create resume record
    try:
        resume = await resume_service.create_resume_from_file(
            db=db,
            file=file,
            user_id=current_user.id,
            title=title
        )
        return resume
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

### Integration Points
```yaml
DATABASE:
  - Add resumes table
  - Add foreign key constraint to users
  - Create index on user_id for faster queries

CONFIG:
  - MAX_FILE_SIZE already in config.py
  - ALLOWED_EXTENSIONS already in config.py

ROUTES:
  - Base URL: http://localhost:8000/api/v1
  - Upload: POST /api/v1/resumes/upload
  - List: GET /api/v1/resumes
  - Get: GET /api/v1/resumes/{id}
  - Delete: DELETE /api/v1/resumes/{id}

STORAGE:
  - Upload directory: backend/uploads/
  - Filename pattern: {uuid}.pdf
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
# backend/tests/test_resumes.py
import pytest
from fastapi import status
from io import BytesIO

def create_test_pdf(content: str = "Test Resume Content") -> BytesIO:
    """Create a minimal test PDF."""
    # For testing, we'll mock this or use PyPDF2 to create
    pass

def test_upload_resume_success(client, db, test_user):
    """Test successful resume upload."""
    # Login first to get token
    login_response = client.post("/api/v1/auth/login", data={
        "username": test_user.email,
        "password": "testpass"
    })
    token = login_response.json()["access_token"]

    # Create test PDF
    pdf_content = create_test_pdf("This is a test resume")

    response = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.pdf", pdf_content, "application/pdf")},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["title"] == "resume"
    assert "original_content" in data
    assert data["original_content"] == "This is a test resume"

def test_upload_invalid_file_type(client, db):
    """Test upload with invalid file type fails."""
    # Login and get token
    # ...

    response = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.txt", b"not a pdf", "text/plain")},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_list_resumes_only_user_owned(client, db):
    """Test list resumes returns only user's resumes."""
    # Create multiple users with resumes
    # Login as user1
    # List resumes - should only see user1's resumes

def test_get_resume_by_id(client, db):
    """Test get specific resume."""
    # Upload resume, then get by ID

def test_get_other_user_resume_fails(client, db):
    """Test getting another user's resume fails."""
    # User1 uploads resume
    # User2 tries to access User1's resume - should fail

def test_delete_resume(client, db):
    """Test resume deletion."""
    # Upload resume, delete it, verify it's gone
```

```bash
cd backend
pytest tests/test_resumes.py -v
```

### Level 3: Integration Test
```bash
# Start server
cd backend
uvicorn app.main:app --reload

# Test upload
curl -X POST http://localhost:8000/api/v1/resumes/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@test_resume.pdf" \
  -F "title=My Resume"

# Expected: Resume object with extracted content

# Test list
curl http://localhost:8000/api/v1/resumes \
  -H "Authorization: Bearer YOUR_TOKEN"

# Expected: Array of user's resumes
```

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] No linting errors: `ruff check app/`
- [ ] No type errors: `mypy app/`
- [ ] Can upload PDF via API
- [ ] Text is extracted correctly
- [ ] File validation works (type, size)
- [ ] Users can only see their own resumes
- [ ] Database stores resume records
- [ ] Files are saved to uploads/

---

## Anti-Patterns to Avoid
- ❌ Don't read entire file into memory if very large (stream instead)
- ❌ Don't forget to reset file position with seek(0)
- ❌ Don't allow users to see other users' resumes
- ❌ Don't store files in database - store paths
- ❌ Don't skip file validation - always check type and size
- ❌ Don't forget cleanup for temporary files
- ❌ Don't use sync file operations in async routes

## Confidence Score: 9/10

High confidence due to:
- Clear patterns from existing auth implementation
- Well-documented PyPDF2 library
- Simple CRUD operations
- File upload is standard FastAPI feature
