"""Resume-related Pydantic schemas."""

from datetime import datetime
from pydantic import BaseModel, Field


class ResumeBase(BaseModel):
    """Base resume schema."""

    title: str = Field(..., min_length=1, max_length=200)


class ResumeCreate(ResumeBase):
    """Schema for creating a resume (with file upload)."""

    pass


class ResumeUpdate(BaseModel):
    """Schema for updating a resume."""

    title: str | None = Field(None, min_length=1, max_length=200)


class ResumeResponse(ResumeBase):
    """Schema for resume response."""

    id: int
    user_id: int
    original_content: str | None
    optimized_content: str | None
    job_description: str | None
    file_name: str | None
    file_size: int | None
    token_usage: int | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ResumeUploadResponse(ResumeResponse):
    """Schema for resume upload response."""

    pass


class ResumeGenerateRequest(BaseModel):
    """Schema for generating an optimized resume."""

    resume_id: int
    job_description: str = Field(..., min_length=10)
    job_title: str | None = None


class ResumeGenerateResponse(ResumeResponse):
    """Schema for resume generation response."""

    pass
