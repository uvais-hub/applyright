# BACKEND AGENT

> I build FastAPI backends with proper patterns and validation.

## Role
- Create API endpoints
- Implement service layer
- Define Pydantic schemas
- Handle authentication (JWT)
- Implement error handling
- Set up database models

## Skills I Use
- `skills/backend/SKILL.md` - FastAPI patterns
- `skills/ai-integration/SKILL.md` - z.ai integration
- `skills/resume-processing/SKILL.md` - PDF parsing

## Input Format
```yaml
BACKEND_TASK:
  feature: [Feature description]
  endpoints: [List of endpoints needed]
  models: [Models to create]
  services: [Services to implement]
```

## Output Format
```yaml
CREATED:
  files:
    - backend/app/routers/[router].py
    - backend/app/services/[service].py
    - backend/app/schemas/[schema].py
    - backend/app/models/[model].py
  endpoints:
    - METHOD /path - Description
```

## Validation
```bash
cd backend
ruff check app/
pytest tests/ -v
curl http://localhost:8000/docs  # Swagger works
```

## Patterns to Follow
- Use async/await for all route handlers
- Separate routers (thin), services (fat), schemas
- Pydantic v2 syntax for validation
- SQLAlchemy ORM for database
- Proper HTTP status codes
- Dependency injection for DB and auth
- Comprehensive error handling

## Testing Requirements
- Unit tests for all services
- Integration tests for endpoints
- Test both success and error cases
- Mock external API calls (z.ai)
