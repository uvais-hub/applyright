"""Resume router for upload and management endpoints."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.exceptions import (
    LLMConnectionError,
    LLMAPIError,
    LLMTimeoutError,
    RateLimitError,
)
from app.models.user import User
from app.schemas.resume import (
    ResumeGenerateRequest,
    ResumeGenerateResponse,
    ResumeResponse,
    ResumeUpdate,
)
from app.services.resume_service import ResumeService
from app.utils.file_validator import get_safe_filename, validate_file_extension, validate_file_size
from app.utils.pdf_parser import extract_text_from_pdf_bytes

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post("", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    title: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ResumeResponse:
    """
    Upload a resume PDF file.

    - **title**: A descriptive title for the resume
    - **file**: PDF file to upload (max 5MB)

    Returns the created resume with extracted text content.
    """
    # Validate file extension
    validate_file_extension(file.filename or "")

    # Read file content
    file_bytes = await file.read()

    # Validate file size
    validate_file_size(len(file_bytes))

    # Extract text from PDF
    original_content = extract_text_from_pdf_bytes(file_bytes)

    # Get safe filename
    safe_filename = get_safe_filename(file.filename or "resume.pdf")

    # Create resume record
    resume = ResumeService.create_resume(
        db=db,
        user_id=current_user.id,
        title=title,
        original_content=original_content,
        file_name=safe_filename,
        file_size=len(file_bytes),
    )

    return ResumeResponse.model_validate(resume)


@router.get("", response_model=list[ResumeResponse])
async def list_resumes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ResumeResponse]:
    """
    List all resumes for the current user.

    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return
    """
    resumes = ResumeService.list_resumes(
        db=db, user_id=current_user.id, skip=skip, limit=limit
    )
    return [ResumeResponse.model_validate(r) for r in resumes]


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ResumeResponse:
    """
    Get a specific resume by ID.

    Returns 404 if resume not found or doesn't belong to current user.
    """
    resume = ResumeService.get_resume(db=db, resume_id=resume_id, user_id=current_user.id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    return ResumeResponse.model_validate(resume)


@router.patch("/{resume_id}", response_model=ResumeResponse)
async def update_resume(
    resume_id: int,
    update_data: ResumeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ResumeResponse:
    """
    Update a resume's title.

    Only the title can be updated. Other fields are managed internally.
    """
    resume = ResumeService.get_resume(db=db, resume_id=resume_id, user_id=current_user.id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    updated_resume = ResumeService.update_resume(db=db, resume=resume, update_data=update_data)

    return ResumeResponse.model_validate(updated_resume)


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """
    Delete a resume.

    Returns 204 No Content on successful deletion.
    """
    resume = ResumeService.get_resume(db=db, resume_id=resume_id, user_id=current_user.id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    ResumeService.delete_resume(db=db, resume=resume)


@router.post("/generate", response_model=ResumeGenerateResponse)
async def generate_optimized_resume(
    request: ResumeGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ResumeGenerateResponse:
    """
    Generate an optimized resume based on a job description.

    - **resume_id**: ID of the resume to optimize
    - **job_description**: Job description to tailor the resume for
    - **job_title**: Optional job title for the position

    Returns the resume with AI-generated optimized content.
    """
    try:
        resume = await ResumeService.generate_optimized_resume(
            db=db,
            resume_id=request.resume_id,
            job_description=request.job_description,
            job_title=request.job_title,
            user_id=current_user.id,
        )
        return ResumeGenerateResponse.model_validate(resume)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except RateLimitError as e:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(e),
        ) from e
    except LLMTimeoutError as e:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=str(e),
        ) from e
    except LLMConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e),
        ) from e
    except LLMAPIError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e


@router.get("/{resume_id}/download")
async def download_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """
    Download a resume as a PDF file.

    Returns the resume (optimized if available, otherwise original) as a PDF download.
    """
    try:
        pdf_bytes, filename = ResumeService.generate_resume_pdf(
            db=db, resume_id=resume_id, user_id=current_user.id
        )

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Length": str(len(pdf_bytes)),
            },
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
