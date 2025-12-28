### @ApplyRight Project Awareness & Context
- **Always read `PLANNING.md`** at the start of a new conversation to understand the project's architecture, goals, style, and constraints.
- **Check `TASK.md`** before starting a new task. If the task isn't listed, add it with a brief description and today's date.
- **Use consistent naming conventions, file structure, and architecture patterns** as described in `PLANNING.md`.
- **Use virtual environment** whenever executing Python commands, including for unit tests.

### @ApplyRight Tech Stack
- **Frontend**: React + TypeScript + Vite + Tailwind CSS + React Query
- **Backend**: FastAPI (Python) + Pydantic + SQLAlchemy
- **AI/LLM**: z.ai API (OpenAI-compatible)
- **Auth**: JWT (simple, no OAuth for MVP)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **File Storage**: Local filesystem (uploads/ directory)

### @ApplyRight Code Structure & Modularity
- **Never create a file longer than 500 lines of code.** If a file approaches this limit, refactor by splitting it into modules or helper files.
- **Organize code into clearly separated modules**, grouped by feature or responsibility.
  For backend this looks like:
    - `app/routers/` - API route definitions
    - `app/services/` - Business logic layer
    - `app/schemas/` - Pydantic validation schemas
    - `app/models/` - SQLAlchemy ORM models
    - `app/core/` - Configuration, security, dependencies
  For frontend this looks like:
    - `components/ui/` - Reusable UI components
    - `components/forms/` - Form components
    - `pages/` - Route page components
    - `hooks/` - Custom React hooks
    - `services/` - API client functions
- **Use clear, consistent imports** (prefer relative imports within packages).
- **Use python-dotenv and load_dotenv()** for environment variables.

### @ApplyRight Testing & Reliability
- **Always create Pytest unit tests for new features** (functions, classes, routes, etc).
- **After updating any logic**, check whether existing unit tests need to be updated. If so, do it.
- **Tests should live in a `/tests` folder** mirroring the main app structure.
  - Include at least:
    - 1 test for expected use
    - 1 edge case
    - 1 failure case
- **Frontend tests**: Use vitest for unit tests, React Testing Library for components

### @ApplyRight Task Completion
- **Mark completed tasks in `TASK.md`** immediately after finishing them.
- Add new sub-tasks or TODOs discovered during development to `TASK.md` under a "Discovered During Work" section.

### @ApplyRight Style & Conventions
- **Use Python** for backend with **PEP8**, type hints, and `black` formatting.
- **Use Pydantic** for data validation (v2 syntax).
- **Use FastAPI** for APIs with proper RESTful conventions.
- **Use SQLAlchemy/SQLModel** for ORM.
- **Write docstrings for every function** using the Google style:
  ```python
  def example():
      """
      Brief summary.

      Args:
          param1 (type): Description.

      Returns:
          type: Description.
      """
  ```
- **Frontend**: Use TypeScript for all components, proper type definitions, functional components with hooks.

### @ApplyRight Documentation & Explainability
- **Update `README.md`** when new features are added, dependencies change, or setup steps are modified.
- **Comment non-obvious code** and ensure everything is understandable to a mid-level developer.
- When writing complex logic, **add an inline `# Reason:` comment** explaining the why, not just the what.

### @ApplyRight AI Behavior Rules
- **Never assume missing context. Ask questions if uncertain.**
- **Never hallucinate libraries or functions** – only use known, verified Python/JS packages.
- **Always confirm file paths and module names** exist before referencing them in code or tests.
- **Never delete or overwrite existing code** unless explicitly instructed to or if part of a task from `TASK.md`.
- **Always use async/await** for FastAPI routes and AI service calls.

### @ApplyRight z.ai Integration
- **z.ai API endpoint**: Use the provided API key in environment variable `ZAI_API_KEY`
- **Base URL**: Check z.ai documentation for the correct endpoint (likely OpenAI-compatible)
- **Model**: Use appropriate model for resume optimization (e.g., gpt-4o equivalent)
- **Error handling**: Handle rate limits, timeouts, and API errors gracefully
- **Token tracking**: Monitor usage for cost management

### @ApplyRight Resume Processing Specifics
- **PDF parsing**: Use PyPDF2 or pdfplumber for text extraction
- **Resume optimization**: Focus on keyword matching, skills alignment, and ATS compatibility
- **File storage**: Store uploaded resumes in `backend/uploads/` directory
- **Generated resumes**: Save as PDF with proper formatting

### @ApplyRight Authentication (Simple JWT)
- **Password hashing**: Use passlib with bcrypt
- **JWT tokens**: Short-lived access tokens (15 minutes), optional refresh tokens
- **Auth middleware**: Use FastAPI Depends for protected routes
- **No OAuth for MVP**: Keep it simple with email/password only
