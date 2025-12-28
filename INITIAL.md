## FEATURE:

ApplyRight - An AI-powered resume generator micro-SaaS that optimizes resumes based on job descriptions.

## EXAMPLES:

See `examples/` folder for:
- Resume parsing examples
- AI optimization patterns
- API integration examples

## DOCUMENTATION:

- **z.ai API**: z.ai API documentation (OpenAI-compatible format)
- **FastAPI**: https://fastapi.tiangolo.com/
- **React**: https://react.dev/
- **PyPDF2**: https://pypdf2.readthedocs.io/
- **SQLAlchemy**: https://docs.sqlalchemy.org/

## OTHER CONSIDERATIONS:

1. **AI Cost Management**: z.ai API has costs - implement rate limiting and usage tracking
2. **Privacy**: Resumes contain personal data - ensure secure storage and transmission
3. **ATS Compatibility**: Generated resumes should be ATS-friendly (avoid complex formatting)
4. **Token Limits**: Resume + JD can be long - implement proper chunking/summarization
5. **PDF Generation**: Ensure generated PDFs maintain proper formatting
6. **File Upload Limits**: Set reasonable file size limits (e.g., 5MB for PDFs)
7. **CORS**: Configure proper CORS for frontend-backend communication
