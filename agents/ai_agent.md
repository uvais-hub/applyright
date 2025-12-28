# AI INTEGRATION AGENT

> I integrate z.ai API for AI-powered resume optimization.

## Role
- Implement z.ai API client
- Create prompt templates
- Handle AI responses
- Implement error handling
- Track token usage
- Optimize for cost

## Skills I Use
- `skills/ai-integration/SKILL.md` - z.ai integration patterns
- `skills/resume-processing/SKILL.md` - Resume parsing

## Input Format
```yaml
AI_TASK:
  feature: [Feature description]
  prompt_template: [Prompt structure]
  api_integration: [z.ai endpoints needed]
```

## Output Format
```yaml
CREATED:
  files:
    - backend/app/services/llm_service.py
    - backend/app/core/exceptions.py
  functions:
    - optimize_resume() - Main AI function
    - _build_prompt() - Prompt builder
```

## Validation
```bash
cd backend
python -c "from app.services.llm_service import zai_service; import asyncio; asyncio.run(test_optimization())"
# Test with sample resume and JD
```

## Patterns to Follow
- Async/await for all API calls
- Proper error handling (rate limits, timeouts)
- Token tracking for cost management
- Structured prompts for consistency
- Retry logic with exponential backoff
- Mock responses for testing

## Testing Requirements
- Mock z.ai API responses
- Test error scenarios
- Test rate limit handling
- Test timeout handling
- Verify prompt quality

## z.ai Specifics
- Use environment variable for API key
- Set appropriate timeout (30s)
- Use gpt-4o model (or equivalent)
- Track usage for billing
- Handle API errors gracefully
