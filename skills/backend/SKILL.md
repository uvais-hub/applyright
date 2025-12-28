# FastAPI Backend Skill

## Purpose
Design and implement RESTful API endpoints using FastAPI with proper patterns, validation, and documentation.

## Core Principles
1. RESTful conventions - proper HTTP methods and status codes
2. Consistent naming - lowercase, hyphenated endpoints
3. Proper validation - Pydantic schemas for all inputs
4. Auto documentation - OpenAPI/Swagger built-in
5. Dependency injection - Use FastAPI's DI system
6. Async/await - All route handlers must be async

## HTTP Methods & Status Codes

| Method | Use Case | Success Code |
|--------|----------|--------------|
| GET | Retrieve resource(s) | 200 OK |
| POST | Create new resource | 201 Created |
| PUT | Full update | 200 OK |
| PATCH | Partial update | 200 OK |
| DELETE | Remove resource | 204 No Content |

## Router Pattern

```python
# routers/resumes.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.resume import ResumeCreate, ResumeResponse, ResumeUpdate
from app.services import resume_service
from app.core.dependencies import get_current_user

router = APIRouter(
    prefix="/resumes",
    tags=["resumes"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=List[ResumeResponse])
async def get_resumes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Retrieve all resumes with pagination."""
    return resume_service.get_resumes(db, user_id=current_user.id, skip=skip, limit=limit)

@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Retrieve a specific resume by ID."""
    resume = resume_service.get_resume(db, resume_id=resume_id, user_id=current_user.id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume

@router.post("/", response_model=ResumeResponse, status_code=201)
async def create_resume(
    resume: ResumeCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a new resume."""
    return resume_service.create_resume(db=db, resume=resume, user_id=current_user.id)

@router.patch("/{resume_id}", response_model=ResumeResponse)
async def update_resume(
    resume_id: int,
    resume_update: ResumeUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update resume details."""
    resume = resume_service.update_resume(db, resume_id=resume_id, resume_update=resume_update, user_id=current_user.id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume

@router.delete("/{resume_id}", status_code=204)
async def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete a resume."""
    success = resume_service.delete_resume(db, resume_id=resume_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Resume not found")
    return None
```

## Pydantic Schema Pattern

```python
# schemas/resume.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ResumeBase(BaseModel):
    title: str = Field(..., max_length=200)
    content: str

class ResumeCreate(ResumeBase):
    pass

class ResumeUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None

class ResumeResponse(ResumeBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

## Service Layer Pattern

```python
# services/resume_service.py
from sqlalchemy.orm import Session
from app.models.resume import Resume
from app.schemas.resume import ResumeCreate, ResumeUpdate

def get_resume(db: Session, resume_id: int, user_id: int):
    return db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == user_id).first()

def get_resumes(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(Resume).filter(Resume.user_id == user_id).offset(skip).limit(limit).all()

def create_resume(db: Session, resume: ResumeCreate, user_id: int):
    db_resume = Resume(
        title=resume.title,
        content=resume.content,
        user_id=user_id
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)
    return db_resume

def update_resume(db: Session, resume_id: int, resume_update: ResumeUpdate, user_id: int):
    db_resume = get_resume(db, resume_id=resume_id, user_id=user_id)
    if not db_resume:
        return None

    update_data = resume_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_resume, field, value)

    db.commit()
    db.refresh(db_resume)
    return db_resume

def delete_resume(db: Session, resume_id: int, user_id: int):
    db_resume = get_resume(db, resume_id=resume_id, user_id=user_id)
    if not db_resume:
        return False

    db.delete(db_resume)
    db.commit()
    return True
```

## Main App Setup

```python
# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, resumes, jobs
from app.core.config import settings

app = FastAPI(
    title="ApplyRight API",
    version="1.0.0",
    description="AI-powered resume generator API",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(resumes.router, prefix="/api/v1", tags=["resumes"])
app.include_router(jobs.router, prefix="/api/v1", tags=["jobs"])

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "applyright-api"}
```

## Best Practices
- Use proper HTTP methods
- Return appropriate status codes
- Validate all inputs with Pydantic
- Document endpoints with docstrings
- Use dependency injection for DB sessions
- Implement pagination for list endpoints
- Keep routers thin, services fat
- Always use async for route handlers
- Handle exceptions gracefully
