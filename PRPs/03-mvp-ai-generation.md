name: "MVP Feature 3: AI-Powered Resume Generation"
description: |

## Purpose
Implement AI-powered resume optimization using z.ai API.

## Goal
Generate optimized resumes based on job descriptions using z.ai API.

## Why
- **Business value**: Core feature - converts generic resumes to job-specific ones
- **Integration**: Uses uploaded resumes + job descriptions as input
- **Problems solved**: Saves users time, improves job application success rate

## What
AI resume optimization with:
- z.ai API integration (OpenAI-compatible)
- Job description input
- Prompt engineering for resume optimization
- Streaming responses (optional for MVP)
- Token usage tracking
- Error handling (rate limits, timeouts)

### Success Criteria
- [ ] AI generates optimized resumes
- [ ] Optimization aligns with job description
- [ ] Rate limits are handled gracefully
- [ ] Token usage is tracked
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ
- skill: skills/ai-integration/SKILL.md
  why: z.ai integration patterns, error handling

- skill: skills/backend/SKILL.md
  why: Service layer patterns

- file: PRPs/02-mvp-resume-upload.md
  why: Resume model structure, existing patterns

- url: https://github.com/openai/openai-quickstart-python
  why: OpenAI client usage (z.ai is compatible)

- url: https://platform.openai.com/docs/api-reference/chat
  why: Chat completion API reference
```

### Current Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   └── resume.py              # Has Resume model
│   │   ├── schemas/
│   │   │   └── resume.py              # Has resume schemas
│   │   ├── routers/
│   │   │   └── resumes.py             # Has upload endpoint
│   │   ├── services/
│   │   │   ├── resume_service.py      # Has basic resume operations
│   │   │   └── llm_service.py         # NEW: z.ai integration
│   │   ├── core/
│   │   │   ├── config.py              # Has ZAI_API_KEY, AI settings
│   │   │   └── exceptions.py          # NEW: Custom exceptions
│   │   └── models/
│   │       └── job.py                 # NEW: Job description model
│   └── tests/
│       └── test_resumes.py            # Has resume tests
```

### Desired Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   ├── __init__.py            # Update
│   │   │   ├── resume.py              # Add optimized_content field
│   │   │   └── job.py                 # NEW: Job model
│   │   ├── schemas/
│   │   │   ├── __init__.py            # Update
│   │   │   ├── resume.py              # Add generation schemas
│   │   │   └── job.py                 # NEW: Job schemas
│   │   ├── routers/
│   │   │   └── resumes.py             # Add generate endpoint
│   │   ├── services/
│   │   │   ├── llm_service.py         # NEW: z.ai API client
│   │   │   └── resume_service.py      # Add generation method
│   │   ├── core/
│   │   │   ├── exceptions.py          # NEW: Custom exceptions
│   │   │   └── config.py              # Already has AI settings
│   │   └── prompts/
│   │       ├── __init__.py            # NEW
│   │       └── resume_prompts.py      # NEW: Prompt templates
│   └── tests/
│       └── test_llm_service.py        # NEW: LLM service tests
```

### Known Gotchas & Library Quirks
```python
# CRITICAL: z.ai uses OpenAI-compatible API but may have different base URL
# CRITICAL: Always use async for AI calls (can be slow)
# CRITICAL: Set reasonable timeout (30s) to avoid hanging
# CRITICAL: Handle rate limits (429) with retry logic
# CRITICAL: Track token usage for cost management
# CRITICAL: Resume + JD can be long - may need chunking
# CRITICAL: Prompt quality heavily affects output
# CRITICAL: System prompt should be consistent
# CRITICAL: Temperature 0.7 for creativity but focused
```

## Implementation Blueprint

### Data models and structure

```python
# models/job.py - SQLAlchemy ORM
class Job(Base):
    id: int (PK)
    user_id: int (FK -> users.id)
    title: str                          # Job title
    description: str (Text)             # Full job description
    company: str | None
    created_at: datetime

# schemas/job.py - Pydantic schemas
class JobBase: title, description, company
class JobCreate(JobBase)
class JobResponse(JobBase): id, user_id, created_at

# schemas/resume.py - Add to existing
class ResumeGenerateRequest:
    resume_id: int                      # Existing resume to optimize
    job_description: str                # Job JD
    job_title: str | None               # Optional job title

class ResumeGenerateResponse:
    id: int
    title: str
    original_content: str
    optimized_content: str              # NEW: AI-generated
    job_description: str                # NEW: What we optimized for
    token_usage: int                    # NEW: Tokens used
```

### List of tasks

```yaml
Task 1: Create Custom Exceptions
CREATE backend/app/core/exceptions.py:
  - LLMAPIError (base)
  - RateLimitError (429 responses)
  - TimeoutError (requests that timeout)
  - InvalidPromptError (bad prompts)
  - Follow FastAPI HTTPException patterns

Task 2: Create Job Model and Schemas
CREATE backend/app/models/job.py:
  - PATTERN: Follow Resume model structure
  - Job table with user_id foreign key
  - Text field for description (long content)
  - Add __repr__ method

CREATE backend/app/schemas/job.py:
  - PATTERN: Follow existing schema patterns
  - JobCreate, JobResponse schemas
  - Use Pydantic v2 syntax

UPDATE backend/app/models/__init__.py:
  - Import Job model

UPDATE backend/app/schemas/__init__.py:
  - Import job schemas

Task 3: Create Prompt Templates
CREATE backend/app/prompts/__init__.py:
  - Package init

CREATE backend/app/prompts/resume_prompts.py:
  - SYSTEM_PROMPT constant (role definition)
  - build_optimization_prompt(resume, jd) function
  - Include requirements in prompt (ATS-friendly, keyword alignment)
  - Examples of good prompts in docstring

Task 4: Create LLM Service
CREATE backend/app/services/llm_service.py:
  - PATTERN: See skills/ai-integration/SKILL.md
  - ZAIService class
  - __init__: Setup OpenAI client with z.ai base URL
  - optimize_resume(resume, job_description, job_title) -> str
  - _build_prompt() - Private method
  - _call_api() - Private method with retry logic
  - Track token usage in response
  - Handle timeouts with asyncio.timeout()
  - Handle rate limits

Task 5: Update Resume Model
UPDATE backend/app/models/resume.py:
  - Add optimized_content column (Text, nullable)
  - Add job_description column (Text, nullable)
  - Add token_usage column (Integer, nullable)
  - Create migration or use SQLAlchemy update

Task 6: Update Resume Schemas
UPDATE backend/app/schemas/resume.py:
  - Add ResumeGenerateRequest schema
  - Add ResumeGenerateResponse schema
  - Update ResumeResponse to include new fields
  - Use Pydantic v2 syntax

Task 7: Update Resume Service
UPDATE backend/app/services/resume_service.py:
  - add generate_optimized_resume() method
  - Takes resume_id, job_description, user_id
  - Fetches original resume
  - Calls llm_service.optimize_resume()
  - Updates resume with optimized content
  - Tracks token usage
  - Returns updated resume

Task 8: Add Generate Endpoint
UPDATE backend/app/routers/resumes.py:
  - Add POST /resumes/generate endpoint
  - Requires authentication
  - Accepts resume_id and job_description
  - Returns optimized resume
  - Handles LLM errors gracefully
  - Rate limiting check (optional for MVP)

Task 9: Create Tests
CREATE backend/tests/test_llm_service.py:
  - Mock OpenAI client responses
  - Test successful optimization
  - Test rate limit handling
  - Test timeout handling
  - Test invalid API key handling
  - Test token tracking

UPDATE backend/tests/test_resumes.py:
  - Test generate endpoint with mocked AI
  - Test generate with non-existent resume
  - Test generate with other user's resume (should fail)
  - Test rate limit enforcement (if implemented)

Task 10: Add Job CRUD (Optional for MVP)
CREATE backend/app/routers/jobs.py:
  - POST /jobs - Create job description
  - GET /jobs - List user's jobs
  - GET /jobs/{id} - Get specific job
  - DELETE /jobs/{id} - Delete job

UPDATE backend/app/main.py:
  - Include jobs router
```

### Per task pseudocode

```python
# Task 2: Job model
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from app.database import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    company = Column(String(200), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

# Task 3: Prompts
SYSTEM_PROMPT = """You are an expert resume writer and career coach.
Your task is to optimize resumes to be ATS-friendly and aligned with job requirements.

REQUIREMENTS:
1. Use relevant keywords from the job description
2. Quantify achievements where possible
3. Keep formatting ATS-friendly
4. Maintain honesty - don't fabricate experience
5. Organize content logically
6. Use action verbs
7. Focus on results and impact"""

def build_optimization_prompt(resume_content: str, job_description: str, job_title: str | None = None) -> str:
    title_context = f"\nTarget Role: {job_title}" if job_title else ""

    return f"""Please optimize the following resume for the given job description.

JOB DESCRIPTION:
{job_description}{title_context}

CURRENT RESUME:
{resume_content}

Please provide the optimized resume in a clean, professional format.
Focus on skills and experience that match the job requirements.
Use keywords from the job description naturally throughout the resume."""

# Task 4: LLM Service
from openai import AsyncOpenAI
from app.core.config import settings
from app.core.exceptions import RateLimitError, TimeoutError, LLMAPIError
import asyncio

class ZAIService:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.ZAI_API_KEY,
            base_url=settings.ZAI_BASE_URL
        )

    async def optimize_resume(
        self,
        resume_content: str,
        job_description: str,
        job_title: str | None = None
    ) -> tuple[str, int]:
        """
        Optimize resume for job description.

        Returns:
            (optimized_content, tokens_used)
        """
        from app.prompts.resume_prompts import SYSTEM_PROMPT, build_optimization_prompt

        prompt = build_optimization_prompt(resume_content, job_description, job_title)

        try:
            async with asyncio.timeout(settings.AI_TIMEOUT):
                response = await self.client.chat.completions.create(
                    model=settings.AI_MODEL,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=settings.AI_TEMPERATURE,
                    max_tokens=settings.AI_MAX_TOKENS
                )

                content = response.choices[0].message.content
                tokens = response.usage.total_tokens

                return content, tokens

        except asyncio.TimeoutError:
            raise TimeoutError("AI request timed out")
        except Exception as e:
            error_msg = str(e).lower()
            if "rate limit" in error_msg or "429" in error_msg:
                raise RateLimitError("API rate limit exceeded")
            raise LLMAPIError(f"Resume optimization failed: {str(e)}")

zai_service = ZAIService()

# Task 7: Resume service update
async def generate_optimized_resume(
    db: Session,
    resume_id: int,
    job_description: str,
    job_title: str | None,
    user_id: int
) -> Resume:
    # Get original resume
    resume = get_resume(db, resume_id, user_id)
    if not resume:
        raise ValueError("Resume not found")

    # Call AI service
    optimized_content, tokens = await zai_service.optimize_resume(
        resume_content=resume.original_content,
        job_description=job_description,
        job_title=job_title
    )

    # Update resume
    resume.optimized_content = optimized_content
    resume.job_description = job_description
    resume.token_usage = tokens

    db.commit()
    db.refresh(resume)

    return resume

# Task 8: Generate endpoint
@router.post("/generate", response_model=ResumeGenerateResponse)
async def generate_resume(
    request: ResumeGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate an optimized resume based on job description.

    Requires an existing uploaded resume.
    """
    try:
        resume = await resume_service.generate_optimized_resume(
            db=db,
            resume_id=request.resume_id,
            job_description=request.job_description,
            job_title=request.job_title,
            user_id=current_user.id
        )
        return resume
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RateLimitError as e:
        raise HTTPException(status_code=429, detail=str(e))
    except TimeoutError as e:
        raise HTTPException(status_code=504, detail=str(e))
    except LLMAPIError as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Integration Points
```yaml
ENVIRONMENT:
  - ZAI_API_KEY in .env
  - ZAI_BASE_URL in .env (if different from OpenAI)
  - AI_MODEL in config (default: gpt-4o)

DATABASE:
  - Add columns to resumes table:
    - optimized_content (Text)
    - job_description (Text)
    - token_usage (Integer)
  - Create jobs table

CONFIG:
  - AI_TIMEOUT (30 seconds)
  - AI_MAX_TOKENS (4000)
  - AI_TEMPERATURE (0.7)

ROUTES:
  - POST /api/v1/resumes/generate
    - Body: {resume_id, job_description, job_title?}
    - Response: Resume with optimized_content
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
# backend/tests/test_llm_service.py
import pytest
from unittest.mock import AsyncMock, patch
from app.services.llm_service import zai_service
from app.core.exceptions import RateLimitError, TimeoutError

@pytest.mark.asyncio
async def test_optimize_resume_success():
    """Test successful resume optimization."""
    with patch.object(zai_service.client.chat.completions, 'create') as mock_create:
        # Mock API response
        mock_response = AsyncMock()
        mock_response.choices = [AsyncMock()]
        mock_response.choices[0].message.content = "Optimized resume content"
        mock_response.usage.total_tokens = 1500
        mock_create.return_value = mock_response

        content, tokens = await zai_service.optimize_resume(
            resume_content="Original resume",
            job_description="Job description"
        )

        assert content == "Optimized resume content"
        assert tokens == 1500

@pytest.mark.asyncio
async def test_optimize_resume_rate_limit():
    """Test rate limit handling."""
    with patch.object(zai_service.client.chat.completions, 'create') as mock_create:
        mock_create.side_effect = Exception("429 rate limit exceeded")

        with pytest.raises(RateLimitError):
            await zai_service.optimize_resume(
                resume_content="Resume",
                job_description="JD"
            )

@pytest.mark.asyncio
async def test_optimize_resume_timeout():
    """Test timeout handling."""
    with patch.object(zai_service.client.chat.completions, 'create') as mock_create:
        import asyncio
        mock_create.side_effect = asyncio.TimeoutError()

        with pytest.raises(TimeoutError):
            await zai_service.optimize_resume(
                resume_content="Resume",
                job_description="JD"
            )

# backend/tests/test_resumes.py (additions)
def test_generate_resume_success(client, db):
    """Test resume generation endpoint."""
    # Upload resume first, then generate

def test_generate_nonexistent_resume(client, db):
    """Test generate with non-existent resume fails."""

def test_generate_other_user_resume_fails(client, db):
    """Test generating from another user's resume fails."""
```

```bash
cd backend
pytest tests/test_llm_service.py tests/test_resumes.py -v
```

### Level 3: Integration Test
```bash
# Start server with real API key
cd backend
export ZAI_API_KEY=your_actual_key
uvicorn app.main:app --reload

# Generate optimized resume
curl -X POST http://localhost:8000/api/v1/resumes/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_id": 1,
    "job_description": "Senior Python Developer with 5+ years experience in FastAPI, PostgreSQL, and cloud services.",
    "job_title": "Senior Python Developer"
  }'

# Expected: Resume object with optimized_content field containing AI-generated resume
```

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] No linting errors: `ruff check app/`
- [ ] No type errors: `mypy app/`
- [ ] AI service generates optimized resumes
- [ ] Token usage is tracked
- [ ] Rate limits are handled
- [ ] Timeouts are handled
- [ ] Invalid API keys show proper error
- [ ] Optimized content aligns with JD
- [ ] Prompt produces quality output

---

## Anti-Patterns to Avoid
- ❌ Don't put API key in code - use environment variable
- ❌ Don't use sync calls - all AI operations must be async
- ❌ Don't skip error handling - AI APIs can fail
- ❌ Don't ignore rate limits - implement retry logic
- ❌ Don't use high temperature - 0.7 is good for resumes
- ❌ Don't forget to track tokens for cost management
- ❌ Don't hardcode prompts - make them configurable
- ❌ Don't generate fake experience - stay honest

## Confidence Score: 8/10

Good confidence due to:
- OpenAI client is well-documented
- Clear patterns from existing code
- Simple API integration

Minor uncertainty on:
- Exact z.ai API behavior (may differ from OpenAI)
- Optimal prompt engineering (may need iteration)
