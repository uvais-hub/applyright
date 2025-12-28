name: "MVP Feature 1: User Authentication (JWT)"
description: |

## Purpose
Implement JWT-based user authentication system for ApplyRight MVP.

## Goal
Build a secure authentication system allowing users to register, login, and access protected endpoints.

## Why
- **Business value**: Enables user account management and usage tracking
- **Integration**: Required for all protected features (resume generation, history)
- **Problems solved**: Identifies users, tracks usage limits, secures personal data

## What
Email/password authentication with:
- User registration with email validation
- JWT token-based authentication
- Protected route middleware
- Password hashing with bcrypt

### Success Criteria
- [ ] Users can register with email/password
- [ ] Users can login and receive JWT token
- [ ] Protected routes require valid JWT
- [ ] Passwords are hashed with bcrypt
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ - Include these in your context window
- skill: skills/backend/SKILL.md
  why: FastAPI router patterns, service layer, Pydantic schemas

- url: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
  why: Official FastAPI JWT implementation pattern

- url: https://docs.pydantic.dev/latest/concepts/pydantic_v2/
  why: Pydantic v2 syntax (we use v2, not v1)

- url: https://python-jose.readthedocs.io/en/latest/
  why: JWT encoding/decoding with python-jose

- url: https://passlib.readthedocs.io/
  why: Password hashing with passlib+bcrypt
```

### Current Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── models/         # Empty - need to create User model
│   │   ├── schemas/        # Empty - need auth schemas
│   │   ├── routers/        # Empty - need auth router
│   │   ├── services/       # Empty - need auth_service
│   │   ├── core/           # Empty - need security, deps, config
│   │   └── main.py         # Empty - need to create
│   └── tests/              # Empty - need auth tests
```

### Desired Codebase tree
```bash
apply-right/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── user.py              # SQLAlchemy User model
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── auth.py              # Login, Register, Token schemas
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   └── auth.py              # /login, /register endpoints
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── auth_service.py      # Business logic for auth
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py            # Settings with pydantic-settings
│   │   │   ├── security.py          # JWT, password hashing
│   │   │   └── deps.py              # FastAPI dependencies (get_db, get_current_user)
│   │   ├── database.py              # Database connection
│   │   └── main.py                  # FastAPI app entry point
│   ├── tests/
│   │   ├── __init__.py
│   │   └── test_auth.py             # Auth tests
│   ├── requirements.txt
│   └── .env.example
```

### Known Gotchas & Library Quirks
```python
# CRITICAL: FastAPI requires async functions for all route handlers
# CRITICAL: Pydantic v2 uses .model_dump() not .dict()
# CRITICAL: python-jose requires algorithm specification for JWT
# CRITICAL: Password hashing must use bcrypt with passlib
# CRITICAL: OAuth2PasswordRequestForm expects form data with username field (we map to email)
# CRITICAL: Database session must be yielded in dependency for proper cleanup
# CRITICAL: JWT tokens should have expiration (15 minutes for access token)
# CRITICAL: Use absolute imports within packages for clarity
```

## Implementation Blueprint

### Data models and structure

```python
# models/user.py - SQLAlchemy ORM
class User(Base):
    id: int (PK)
    email: str (unique, indexed)
    hashed_password: str
    full_name: str | None
    is_active: bool (default True)
    created_at: datetime

# schemas/auth.py - Pydantic schemas
class UserBase: email, full_name
class UserCreate(UserBase): password
class UserResponse(UserBase): id, is_active, created_at
class Token: access_token, token_type
class TokenData: email (optional, for decoding JWT)
class LoginRequest: email, password
class RegisterRequest: email, password, full_name (optional)
```

### List of tasks

```yaml
Task 1: Setup Configuration and Environment
CREATE backend/app/core/config.py:
  - PATTERN: Use pydantic-settings for env loading
  - Load: SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
  - Load: DATABASE_URL (SQLite for MVP, PostgreSQL later)
  - Validate required settings on startup

CREATE backend/.env.example:
  - SECRET_KEY (for JWT signing)
  - ALGORITHM (HS256)
  - ACCESS_TOKEN_EXPIRE_MINUTES (15)
  - DATABASE_URL (sqlite:///./applyright.db)

Task 2: Create Database Models and Connection
CREATE backend/app/database.py:
  - PATTERN: SQLAlchemy create_engine with async support
  - Create sessionmaker for DB sessions
  - Implement get_db() dependency generator
  - Include Base for declarative models

CREATE backend/app/models/user.py:
  - PATTERN: SQLAlchemy declarative model
  - User table with email index
  - __repr__ method for debugging

Task 3: Implement Security Utilities
CREATE backend/app/core/security.py:
  - PATTERN: passlib CryptContext for password hashing
  - verify_password(plain, hashed) function
  - get_password_hash(password) function
  - create_access_token(data, expires_delta) function
  - verify_token(token, credentials_exception) function
  - Use python-jose for JWT encoding/decoding

Task 4: Create Pydantic Schemas
CREATE backend/app/schemas/auth.py:
  - PATTERN: Pydantic v2 BaseModel
  - Use EmailStr type for email validation
  - UserCreate, UserResponse, Token schemas
  - Use .model_dump() not .dict()

Task 5: Implement Auth Service Layer
CREATE backend/app/services/auth_service.py:
  - PATTERN: Service layer with business logic
  - get_user_by_email(db, email)
  - create_user(db, user_create)
  - authenticate_user(db, email, password)
  - Return None for failed auth (don't raise)

Task 6: Create Auth Router
CREATE backend/app/routers/auth.py:
  - PATTERN: APIRouter with prefix /auth
  - POST /auth/register - Create new user
  - POST /auth/login - Return JWT token
  - GET /auth/me - Get current user (protected)
  - Use OAuth2PasswordRequestForm for login
  - Use Depends(get_current_user) for protected routes

Task 7: Create FastAPI Dependencies
CREATE backend/app/core/deps.py:
  - PATTERN: FastAPI dependency functions
  - get_db() - Yields database session
  - get_current_user() - Validates JWT, returns User

Task 8: Create Main FastAPI App
CREATE backend/app/main.py:
  - PATTERN: FastAPI app with CORS middleware
  - Include auth router with prefix /api/v1
  - Add health check endpoint
  - Configure CORS for frontend

Task 9: Add Dependencies
UPDATE backend/requirements.txt:
  - fastapi
  - uvicorn
  - sqlalchemy
  - pydantic
  - pydantic-settings
  - python-jose[cryptography]
  - passlib[bcrypt]
  - python-multipart (for form data)

Task 10: Create Tests
CREATE backend/tests/test_auth.py:
  - PATTERN: pytest with fixtures
  - Test registration with valid data
  - Test registration with duplicate email (should fail)
  - Test login with correct credentials
  - Test login with wrong credentials (should fail)
  - Test protected route without token (401)
  - Test protected route with valid token (200)
```

### Per task pseudocode

```python
# Task 3: Security utilities
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain: str, hashed: str) -> bool:
    # PATTERN: Use passlib verify
    return pwd_context.verify(plain, hashed)

def get_password_hash(password: str) -> str:
    # PATTERN: Use passlib hash
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    # GOTCHA: Copy data to avoid modifying original
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    # CRITICAL: Use algorithm from config
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

# Task 6: Auth router
@router.post("/login")
async def_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    # GOTCHA: OAuth2PasswordRequestForm uses 'username' field (we treat as email)
    user = auth_service.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        # PATTERN: Return 401 for auth failures
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# Task 7: Current user dependency
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # PATTERN: Try/except for JWTError
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = auth_service.get_user_by_email(db, email)
    if user is None:
        raise credentials_exception
    return user
```

### Integration Points
```yaml
ENVIRONMENT:
  - Create backend/.env from .env.example
  - Generate SECRET_KEY with: openssl rand -hex 32
  - Set DATABASE_URL=sqlite:///./applyright.db

DATABASE:
  - SQLite for MVP (single file, no setup)
  - Run: sqlite3 applyright.db to inspect
  - Migration: Create tables via SQLAlchemy on startup (for MVP)

CONFIG:
  - Add to backend/app/main.py
  - Create tables on startup: Base.metadata.create_all(bind=engine)
  - This is simple for MVP, use Alembic for production later

ROUTES:
  - Base URL: http://localhost:8000/api/v1
  - Auth endpoints: /api/v1/auth/login, /api/v1/auth/register, /api/v1/auth/me
```

## Validation Loop

### Level 1: Syntax & Style
```bash
# Run these FIRST - fix any errors before proceeding
cd backend
ruff check app/ --fix              # Auto-fix style issues
mypy app/                          # Type checking

# Expected: No errors. If errors, READ and fix.
```

### Level 2: Unit Tests
```python
# backend/tests/test_auth.py
import pytest
from fastapi.testclient import TestClient

def test_register_success(client, db):
    """Test successful user registration"""
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

def test_register_duplicate_email(client, db):
    """Test registration with duplicate email fails"""
    # Register first user
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    # Try to register again
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "different123"
    })
    assert response.status_code == 400

def test_login_success(client, db):
    """Test successful login"""
    # Register user first
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    # Login
    response = client.post("/api/v1/auth/login", data={
        "username": "test@example.com",
        "password": "testpass123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password(client, db):
    """Test login with wrong password fails"""
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    response = client.post("/api/v1/auth/login", data={
        "username": "test@example.com",
        "password": "wrongpass"
    })
    assert response.status_code == 401

def test_protected_route_without_token(client):
    """Test protected route returns 401 without token"""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401

def test_protected_route_with_token(client, db):
    """Test protected route works with valid token"""
    # Register and login
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    login_response = client.post("/api/v1/auth/login", data={
        "username": "test@example.com",
        "password": "testpass123"
    })
    token = login_response.json()["access_token"]

    # Access protected route
    response = client.get("/api/v1/auth/me", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
```

```bash
# Run and iterate until passing:
cd backend
pytest tests/test_auth.py -v

# Expected: All tests pass
# If failing: Read error, understand root cause, fix code, re-run
```

### Level 3: Integration Test
```bash
# Start the server
cd backend
uvicorn app.main:app --reload

# Test registration
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"testpass123","full_name":"Test User"}'

# Expected: {"id":1,"email":"test@example.com","full_name":"Test User","is_active":true,"created_at":"..."}

# Test login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=testpass123"

# Expected: {"access_token":"...","token_type":"bearer"}

# Test protected route (replace TOKEN with actual token)
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer TOKEN"

# Expected: {"id":1,"email":"test@example.com",...}

# Test health check
curl http://localhost:8000/health

# Expected: {"status":"healthy","service":"applyright-api"}

# Check API docs
curl http://localhost:8000/docs

# Expected: Swagger UI loads showing all endpoints
```

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] No linting errors: `ruff check app/`
- [ ] No type errors: `mypy app/`
- [ ] Manual registration works via curl
- [ ] Manual login works and returns token
- [ ] Protected route requires token (401 without)
- [ ] Protected route works with token (200 with)
- [ ] Passwords are hashed in database (verify with sqlite3)
- [ ] JWT tokens expire correctly
- [ ] API docs show all endpoints at /docs

---

## Anti-Patterns to Avoid
- ❌ Don't store passwords in plain text - always hash
- ❌ Don't use sync functions for FastAPI routes - use async
- ❌ Don't forget to expire JWT tokens
- ❌ Don't use .dict() on Pydantic models - use .model_dump()
- ❌ Don't hardcode SECRET_KEY - use environment variable
- ❌ Don't skip email validation - use EmailStr type
- ❌ Don't return full user object in token - only email (sub)

## Confidence Score: 9/10

High confidence due to:
- Well-documented FastAPI patterns
- Clear skill file to follow
- Standard JWT authentication flow
- Comprehensive validation gates

Minor uncertainty on exact Pydantic v2 syntax but documentation is clear.
