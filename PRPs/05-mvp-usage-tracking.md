name: "MVP Feature 5: Usage Tracking and Rate Limiting"
description: |

## Purpose
Implement usage tracking and rate limiting for free tier and future paid plans.

## Goal
Track user resume generation usage and enforce daily/monthly limits.

## Why
- **Business value**: Enables freemium model (3 free generations/month)
- **Integration**: Required for all resume operations
- **Problems solved**: Controls API costs, encourages upgrades

## What
Usage tracking with:
- Generation count tracking
- Daily/monthly limits
- Usage display for users
- Rate limiting enforcement
- Upgrade prompts (optional for MVP)

### Success Criteria
- [ ] User generations are tracked
- [ ] Free tier limits are enforced
- [ ] Users can see their usage
- [ ] Clear error when limit exceeded
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ
- skill: skills/backend/SKILL.md
  why: Service layer patterns

- file: PRPs/01-mvp-authentication.md
  why: User model structure

- file: PRPs/03-mvp-ai-generation.md
  why: Integration point for tracking

- url: https://fastapi.tiangolo.com/tutorial/dependencies/
  why: Dependency injection for limits
```

### Current Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   ├── user.py              # Existing User model
│   │   │   └── usage.py             # NEW: Usage tracking model
│   │   ├── schemas/
│   │   │   ├── user.py              # Existing user schemas
│   │   │   └── usage.py             # NEW: Usage schemas
│   │   ├── routers/
│   │   │   ├── auth.py              # Existing
│   │   │   └── usage.py             # NEW: Usage endpoints
│   │   ├── services/
│   │   │   ├── usage_service.py     # NEW: Usage tracking service
│   │   │   └── resume_service.py    # Update to track usage
│   │   └── core/
│   │       ├── deps.py              # Update with usage limit check
│   │       └── config.py            # Has DAILY_GENERATION_LIMIT
│   └── tests/
│       └── test_usage.py            # NEW: Usage tests
```

### Desired Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   ├── __init__.py          # Update
│   │   │   └── usage.py             # NEW: Usage record model
│   │   ├── schemas/
│   │   │   ├── __init__.py          # Update
│   │   │   └── usage.py             # NEW: Usage response schemas
│   │   ├── routers/
│   │   │   ├── __init__.py          # Update
│   │   │   └── usage.py             # NEW: Usage info endpoint
│   │   ├── services/
│   │   │   ├── __init__.py          # Update
│   │   │   ├── usage_service.py     # NEW: Usage tracking logic
│   │   │   └── resume_service.py    # Add usage tracking
│   │   └── core/
│   │       ├── deps.py              # Add check_usage_limit dependency
│   │       └── limits.py            # NEW: Limit checking logic
│   └── tests/
│       └── test_usage.py            # NEW: Usage tracking tests
```

### Known Gotchas & Library Quirks
```python
# CRITICAL: Usage tracking must be atomic (avoid race conditions)
# CRITICAL: Check limits BEFORE calling AI API (save costs)
# CRITICAL: Track usage even if AI fails (user attempted generation)
# CRITICAL: Use date/timedelta for daily/monthly calculations
# CRITICAL: Consider timezone for daily limits (use UTC)
# CRITICAL: Free tier is monthly (not daily) for MVP
# CRITICAL: Clear error messages guide users to upgrade
```

## Implementation Blueprint

### Data models and structure

```python
# models/usage.py - SQLAlchemy ORM
class Usage(Base):
    id: int (PK)
    user_id: int (FK -> users.id)
    action: str                          # "resume_generation"
    timestamp: datetime (server_default=now)
    tokens_used: int | None               # Track AI tokens
    resume_id: int | None                 # Related resume

# schemas/usage.py - Pydantic schemas
class UsageResponse:
    generations_used: int                 # This month
    generations_limit: int                # Monthly limit
    can_generate: bool
    reset_date: str                       # When limit resets
    total_tokens_used: int                # Total usage

class UserWithUsage(UserResponse):
    generations_used: int
    generations_remaining: int
```

### List of tasks

```yaml
Task 1: Create Usage Model
CREATE backend/app/models/usage.py:
  - PATTERN: Follow existing model structure
  - Usage table with user_id foreign key
  - action field (for future extensibility)
  - timestamp with server_default
  - tokens_used, resume_id fields
  - Add __repr__ method
  - Add index on (user_id, timestamp) for queries

UPDATE backend/app/models/__init__.py:
  - Import Usage model

Task 2: Create Usage Schemas
CREATE backend/app/schemas/usage.py:
  - PATTERN: Follow existing schema patterns
  - UsageResponse schema
  - UserWithUsage schema (extends UserResponse)
  - MonthlyUsage schema for stats

UPDATE backend/app/schemas/__init__.py:
  - Import usage schemas

Task 3: Create Usage Service
CREATE backend/app/services/usage_service.py:
  - PATTERN: Follow service layer patterns
  - get_user_usage(db, user_id) -> UsageResponse
  - check_usage_limit(db, user_id) -> bool
  - record_usage(db, user_id, action, **kwargs) -> Usage
  - get_monthly_count(db, user_id) -> int
  - get_reset_date() -> date
  - calculate_remaining(limit, used) -> int

Task 4: Create Limit Checking Dependency
CREATE backend/app/core/limits.py:
  - check_usage_limit() dependency function
  - Raises HTTPException if limit exceeded
  - Takes db and current_user
  - Returns usage info
  - Clear error message with upgrade hint

UPDATE backend/app/core/deps.py:
  - Export check_usage_limit

Task 5: Update Resume Service
UPDATE backend/app/services/resume_service.py:
  - Import usage_service
  - Check usage limit before generating
  - Record usage after generation
  - Pass tokens_used to usage record

Task 6: Create Usage Router
CREATE backend/app/routers/usage.py:
  - PATTERN: Follow router patterns
  - GET /usage/me - Get current user's usage
  - Requires authentication
  - Returns usage stats and limits
  - Shows when limit resets

UPDATE backend/app/routers/__init__.py:
  - Import usage router

Task 7: Update Main App
UPDATE backend/app/main.py:
  - Import and include usage router
  - Prefix: /api/v1

Task 8: Update Auth Response
UPDATE backend/app/routers/auth.py:
  - Update /auth/me endpoint
  - Return usage info with user
  - Use UserWithUsage schema

Task 9: Create Tests
CREATE backend/tests/test_usage.py:
  - Test get_user_usage returns correct counts
  - Test check_usage_limit allows within limit
  - Test check_usage_limit blocks at limit
  - Test record_usage increments count
  - Test usage resets monthly
  - Test timezone handling (use UTC)

UPDATE backend/tests/test_resumes.py:
  - Test generation blocked when limit reached
  - Test generation tracked in usage
  - Test multiple generations counted correctly

Task 10: Add User Plan Fields (Optional for MVP)
UPDATE backend/app/models/user.py:
  - Add plan field (default="free")
  - Add monthly_limit field (default=3 for free)
  - Allow future plan upgrades
```

### Per task pseudocode

```python
# Task 1: Usage model
from sqlalchemy import Column, Integer, ForeignKey, DateTime, String
from sqlalchemy.sql import func

class Usage(Base):
    __tablename__ = "usage"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String(50), nullable=False, default="resume_generation")
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    tokens_used = Column(Integer, nullable=True)
    resume_id = Column(Integer, nullable=True)

    __table_args__ = (
        Index('idx_user_usage_timestamp', 'user_id', 'timestamp'),
    )

# Task 3: Usage service
from datetime import datetime, timedelta
from sqlalchemy import func

class UsageService:
    def get_monthly_count(self, db: Session, user_id: int) -> int:
        """Get count of resume generations this month."""
        # Start of current month (UTC)
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        count = db.query(Usage).filter(
            Usage.user_id == user_id,
            Usage.action == "resume_generation",
            Usage.timestamp >= start_of_month
        ).count()

        return count

    def check_usage_limit(self, db: Session, user_id: int, limit: int) -> tuple[bool, int]:
        """Check if user can generate more resumes."""
        used = self.get_monthly_count(db, user_id)
        remaining = max(0, limit - used)
        can_generate = remaining > 0
        return can_generate, remaining

    def record_usage(
        self,
        db: Session,
        user_id: int,
        action: str = "resume_generation",
        tokens_used: int | None = None,
        resume_id: int | None = None
    ) -> Usage:
        """Record a usage event."""
        usage = Usage(
            user_id=user_id,
            action=action,
            tokens_used=tokens_used,
            resume_id=resume_id
        )
        db.add(usage)
        db.commit()
        db.refresh(usage)
        return usage

    def get_user_usage(self, db: Session, user_id: int, limit: int) -> dict:
        """Get complete usage info for user."""
        used = self.get_monthly_count(db, user_id)
        remaining = max(0, limit - used)

        # Calculate reset date (first of next month)
        now = datetime.utcnow()
        if now.month == 12:
            reset_date = now.replace(year=now.year + 1, month=1, day=1)
        else:
            reset_date = now.replace(month=now.month + 1, day=1)

        return {
            "generations_used": used,
            "generations_limit": limit,
            "generations_remaining": remaining,
            "can_generate": remaining > 0,
            "reset_date": reset_date.isoformat()
        }

usage_service = UsageService()

# Task 4: Limit dependency
from fastapi import Depends, HTTPException, status
from app.services.usage_service import usage_service
from app.core.config import settings

async def check_usage_limit(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> User:
    """Check if user has not exceeded usage limit."""
    limit = settings.DAILY_GENERATION_LIMIT  # Actually monthly for MVP

    can_generate, remaining = usage_service.check_usage_limit(db, current_user.id, limit)

    if not can_generate:
        usage_info = usage_service.get_user_usage(db, current_user.id, limit)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": "Monthly generation limit exceeded",
                "limit": limit,
                "reset_date": usage_info["reset_date"],
                "message": "You've used all your free generations. Upgrade to Pro for unlimited access."
            }
        )

    return current_user

# Task 5: Resume service update
async def generate_optimized_resume(
    db: Session,
    resume_id: int,
    job_description: str,
    job_title: str | None,
    user_id: int
) -> Resume:
    # Check usage limit FIRST
    limit = settings.DAILY_GENERATION_LIMIT
    can_generate, _ = usage_service.check_usage_limit(db, user_id, limit)

    if not can_generate:
        raise ValueError("Monthly generation limit exceeded")

    # ... existing generation logic ...

    # Record usage after successful generation
    usage_service.record_usage(
        db=db,
        user_id=user_id,
        tokens_used=tokens
    )

    return resume

# Task 6: Usage router
@router.get("/me", response_model=UsageResponse)
async def get_usage(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's usage information."""
    limit = settings.DAILY_GENERATION_LIMIT

    usage_info = usage_service.get_user_usage(db, current_user.id, limit)

    return UsageResponse(**usage_info)
```

### Integration Points
```yaml
DATABASE:
  - Create usage table
  - Add index for efficient queries
  - Foreign key to users

CONFIG:
  - DAILY_GENERATION_LIMIT (actually monthly)
  - Default: 10 for free tier

ROUTES:
  - GET /api/v1/usage/me - Get usage info
  - Applied to: POST /api/v1/resumes/generate

MODELS:
  - Usage records every generation
  - Can be extended for other actions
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
# backend/tests/test_usage.py
import pytest
from datetime import datetime, timedelta
from app.services.usage_service import usage_service
from app.models.usage import Usage

def test_get_monthly_count_zero(db, test_user):
    """Test new user has zero usage."""
    count = usage_service.get_monthly_count(db, test_user.id)
    assert count == 0

def test_record_usage_increments_count(db, test_user):
    """Test recording usage increments count."""
    usage_service.record_usage(db, test_user.id)
    count = usage_service.get_monthly_count(db, test_user.id)
    assert count == 1

def test_check_usage_limit_within_limit(db, test_user):
    """Test check returns True when under limit."""
    can_generate, remaining = usage_service.check_usage_limit(db, test_user.id, limit=10)
    assert can_generate is True
    assert remaining == 10

def test_check_usage_limit_at_limit(db, test_user):
    """Test check returns False when at limit."""
    # Record 10 usages
    for _ in range(10):
        usage_service.record_usage(db, test_user.id)

    can_generate, remaining = usage_service.check_usage_limit(db, test_user.id, limit=10)
    assert can_generate is False
    assert remaining == 0

def test_usage_resets_monthly(db, test_user):
    """Test usage count resets monthly."""
    # Record usage last month
    last_month = datetime.utcnow() - timedelta(days=35)
    usage = Usage(
        user_id=test_user.id,
        action="resume_generation",
        timestamp=last_month
    )
    db.add(usage)
    db.commit()

    # Current month should have 0 usage
    count = usage_service.get_monthly_count(db, test_user.id)
    assert count == 0

def test_get_user_usage_info(db, test_user):
    """Test get_user_usage returns complete info."""
    usage_service.record_usage(db, test_user.id)

    info = usage_service.get_user_usage(db, test_user.id, limit=10)

    assert info["generations_used"] == 1
    assert info["generations_limit"] == 10
    assert info["generations_remaining"] == 9
    assert info["can_generate"] is True
    assert "reset_date" in info

# backend/tests/test_resumes.py (additions)
def test_generate_blocked_at_limit(client, db):
    """Test generation blocked when limit reached."""
    # Create user and use all generations
    # Attempt another generation
    # Should return 429 error

def test_generate_decrements_remaining(client, db):
    """Test generation decreases remaining count."""
    # Get initial usage
    # Generate resume
    # Check usage decreased
```

```bash
cd backend
pytest tests/test_usage.py tests/test_resumes.py -v
```

### Level 3: Integration Test
```bash
# Start server
cd backend
uvicorn app.main:app --reload

# Check usage
curl http://localhost:8000/api/v1/usage/me \
  -H "Authorization: Bearer YOUR_TOKEN"

# Expected:
# {
#   "generations_used": 2,
#   "generations_limit": 10,
#   "generations_remaining": 8,
#   "can_generate": true,
#   "reset_date": "2025-02-01T00:00:00"
# }

# Try to generate at limit (should fail)
# Use up all generations, then try again

# Expected:
# {
#   "detail": {
#     "error": "Monthly generation limit exceeded",
#     "limit": 10,
#     "reset_date": "2025-02-01T00:00:00",
#     "message": "You've used all your free generations..."
#   }
# }
```

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] No linting errors: `ruff check app/`
- [ ] No type errors: `mypy app/`
- [ ] Usage is tracked correctly
- [ ] Limits are enforced
- [ ] Clear error when limit exceeded
- [ ] Usage endpoint returns correct info
- [ ] Usage resets monthly
- [ ] Multiple generations counted correctly
- [ ] Error message includes upgrade hint

---

## Anti-Patterns to Avoid
- ❌ Don't check limits AFTER generation - check BEFORE
- ❌ Don't forget to track usage even on AI failure
- ❌ Don't use local time for monthly reset - use UTC
- ❌ Don't allow negative remaining counts
- ❌ Don't hide reset date from users
- ❌ Don't forget to index usage table for performance
- ❌ Don't make error messages vague - be specific
- ❌ Don't hardcode limit in multiple places - use config

## Confidence Score: 10/10

Very high confidence due to:
- Simple CRUD operations
- Clear business logic
- No external dependencies
- Well-defined requirements
- Standard database operations
