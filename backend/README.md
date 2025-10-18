# SmartBot Backend

AI-powered recruitment platform backend API built with FastAPI.

## Features

- Authentication with JWT tokens
- Real-time WebSocket chat
- AI-powered candidate matching
- Multi-language support
- PostgreSQL database with SQLAlchemy
- Redis for session management

## Development

```bash
# Install dependencies
pip install -e .

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

- OpenAPI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
