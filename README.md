# ApplyRight

AI-powered resume generator micro-SaaS that optimizes resumes based on job descriptions.

## Project Structure

```
apply-right/
├── .claude/              # Claude Code agent configuration
├── agents/               # Agent definitions for development
├── skills/               # Reusable skill definitions
├── PRPs/                 # Project Requirements & Plans
├── backend/              # FastAPI Python backend
│   ├── app/
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic validation schemas
│   │   ├── routers/      # API route handlers
│   │   ├── services/     # Business logic
│   │   ├── core/         # Config, security, dependencies
│   │   └── main.py       # FastAPI app
│   ├── tests/            # Backend tests
│   └── requirements.txt
├── frontend/             # React + TypeScript frontend
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Route pages
│   │   ├── hooks/        # Custom hooks
│   │   ├── services/     # API client
│   │   ├── context/      # React context
│   │   └── types/        # TypeScript types
│   └── package.json
├── shared/               # Shared types and utilities
└── docker-compose.yml
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | React 18 + TypeScript + Vite + Tailwind CSS |
| Backend | FastAPI (Python) |
| AI/LLM | z.ai API |
| Auth | JWT (email/password) |
| Database | PostgreSQL (SQLite for local dev) |
| File Processing | PyPDF2, ReportLab |

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- z.ai API key

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env and add your ZAI_API_KEY and generate a SECRET_KEY
# SECRET_KEY can be generated with: openssl rand -hex 32

# Run the server
uvicorn app.main:app --reload
```

The backend will be available at `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env

# Run dev server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Running Tests

Backend:
```bash
cd backend
pytest tests/ -v
```

Frontend:
```bash
cd frontend
npm test
```

## Development Workflow

This project uses PRPs (Project Requirements & Plans) for feature development:

1. **Create a PRP**: Use `/generate-prp` command to create a detailed plan
2. **Execute the PRP**: Use `/execute-prp` command to implement the feature
3. **Validate**: Run tests and validation checks

See `PRPs/01-mvp-authentication.md` for an example PRP.

## MVP Features

- [ ] User authentication (JWT)
- [ ] Resume upload (PDF)
- [ ] Job description input
- [ ] AI-powered resume optimization
- [ ] Download optimized resume
- [ ] Usage tracking

## Project Guidelines

See `CLAUDE.md` for:
- Code structure patterns
- Testing requirements
- Style conventions
- AI behavior rules

## License

MIT

## Sources

- [AI Full Stack Development Kit](https://github.com/manojkanur/AI_FullStack_Development_Kit)
