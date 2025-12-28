# z.ai AI Integration Skill

## Purpose
Integrate z.ai API (OpenAI-compatible) for AI-powered resume optimization and generation.

## Core Principles
1. **Async operations**: All AI calls must be async
2. **Error handling**: Handle rate limits, timeouts, and API errors gracefully
3. **Token tracking**: Monitor usage for cost management
4. **Prompt engineering**: Use structured prompts for consistent results
5. **Streaming**: Consider streaming for long responses (optional for MVP)

## Configuration

```python
# services/llm_service.py
from openai import AsyncOpenAI
from app.core.config import settings

class ZAIService:
    """z.ai API client for resume optimization."""

    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.ZAI_API_KEY,
            base_url=settings.ZAI_BASE_URL  # e.g., "https://api.z.ai/v1"
        )

    async def optimize_resume(
        self,
        resume_content: str,
        job_description: str,
        model: str = "gpt-4o"
    ) -> str:
        """
        Optimize resume for a specific job description.

        Args:
            resume_content: Original resume text
            job_description: Target job description
            model: AI model to use

        Returns:
            Optimized resume content
        """
        prompt = self._build_optimization_prompt(resume_content, job_description)

        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert resume writer and career coach. Optimize resumes to be ATS-friendly and aligned with job requirements."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=4000
            )

            return response.choices[0].message.content

        except Exception as e:
            # Handle API errors
            raise LLMAPIError(f"Resume optimization failed: {str(e)}")

    def _build_optimization_prompt(self, resume: str, jd: str) -> str:
        """Build structured prompt for resume optimization."""
        return f"""
Please optimize the following resume for the given job description.

JOB DESCRIPTION:
{jd}

CURRENT RESUME:
{resume}

REQUIREMENTS:
1. Align skills and experience with job requirements
2. Use relevant keywords from the job description
3. Quantify achievements where possible
4. Keep formatting ATS-friendly
5. Maintain honesty - don't fabricate experience
6. Organize content logically

Please provide the optimized resume in a clean, professional format.
"""

zai_service = ZAIService()
```

## Service Layer Pattern

```python
# services/resume_service.py
from sqlalchemy.orm import Session
from app.models.resume import Resume
from app.schemas.resume import ResumeCreate
from app.services.llm_service import zai_service
from app.utils.pdf_parser import extract_text_from_pdf

class ResumeService:
    """Service layer for resume operations."""

    async def generate_optimized_resume(
        self,
        db: Session,
        resume_file: UploadFile,
        job_description: str,
        user_id: int
    ) -> Resume:
        """
        Generate an optimized resume based on job description.

        Args:
            db: Database session
            resume_file: Uploaded resume file (PDF)
            job_description: Target job description
            user_id: Current user ID

        Returns:
            Created resume record
        """
        # Step 1: Extract text from uploaded resume
        original_content = await extract_text_from_pdf(resume_file)

        # Step 2: Call AI to optimize resume
        optimized_content = await zai_service.optimize_resume(
            resume_content=original_content,
            job_description=job_description
        )

        # Step 3: Save to database
        resume = Resume(
            title=f"Optimized Resume - {datetime.now().strftime('%Y-%m-%d')}",
            original_content=original_content,
            optimized_content=optimized_content,
            job_description=job_description,
            user_id=user_id
        )

        db.add(resume)
        db.commit()
        db.refresh(resume)

        # Step 4: Track usage
        await self._track_usage(user_id, db)

        return resume

    async def _track_usage(self, user_id: int, db: Session):
        """Track AI usage for billing/rate limiting."""
        # Implementation depends on billing model
        pass

resume_service = ResumeService()
```

## Error Handling

```python
# core/exceptions.py
class LLMAPIError(Exception):
    """Base exception for LLM API errors."""
    pass

class RateLimitError(LLMAPIError):
    """Raised when API rate limit is exceeded."""
    pass

class TimeoutError(LLMAPIError):
    """Raised when API request times out."""
    pass

# In llm_service.py
from app.core.exceptions import RateLimitError, TimeoutError
import asyncio

async def optimize_resume(self, resume_content: str, job_description: str) -> str:
    try:
        async with asyncio.timeout(30):  # 30 second timeout
            return await self._call_api(resume_content, job_description)
    except asyncio.TimeoutError:
        raise TimeoutError("AI request timed out")
    except Exception as e:
        if "rate limit" in str(e).lower():
            raise RateLimitError("API rate limit exceeded")
        raise LLMAPIError(f"AI optimization failed: {str(e)}")
```

## Router Integration

```python
# routers/resumes.py
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.dependencies import get_current_user
from app.schemas.resume import ResumeResponse, ResumeGenerateRequest
from app.services.resume_service import resume_service

router = APIRouter(prefix="/resumes", tags=["resumes"])

@router.post("/generate", response_model=ResumeResponse)
async def generate_resume(
    resume_file: UploadFile = File(...),
    job_description: str = Form(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Generate an optimized resume based on job description.

    - **resume_file**: PDF file of current resume
    - **job_description**: Target job description text
    """
    if not resume_file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    try:
        resume = await resume_service.generate_optimized_resume(
            db=db,
            resume_file=resume_file,
            job_description=job_description,
            user_id=current_user.id
        )
        return resume
    except RateLimitError as e:
        raise HTTPException(status_code=429, detail=str(e))
    except TimeoutError as e:
        raise HTTPException(status_code=504, detail=str(e))
```

## Configuration Settings

```python
# core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Keys
    ZAI_API_KEY: str
    ZAI_BASE_URL: str = "https://api.z.ai/v1"

    # AI Settings
    AI_MODEL: str = "gpt-4o"
    AI_MAX_TOKENS: int = 4000
    AI_TEMPERATURE: float = 0.7
    AI_TIMEOUT: int = 30

    # Rate Limits
    DAILY_GENERATION_LIMIT: int = 10  # For free tier

    class Config:
        env_file = ".env"

settings = Settings()
```

## Best Practices
- Always use async for AI calls
- Set reasonable timeouts (30-60 seconds)
- Implement retry logic with exponential backoff
- Track token usage for cost management
- Cache results when appropriate
- Use structured prompts for consistency
- Handle rate limits gracefully
- Log API errors for debugging
- Validate input before sending to API
- Consider streaming for long responses (future enhancement)
