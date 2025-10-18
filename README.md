# SmartBot MVP

A smart recruitment platform that matches candidates with job vacancies through AI-powered conversations.

## Features

- **Candidate Flow**: Upload resume → AI chat to clarify gaps → Get matched with vacancies
- **Employer Flow**: Post vacancies → View scored candidates → Review chat transcripts
- **Embeddable Widget**: Standalone web component for easy integration
- **Multi-language Support**: Russian, Kazakh, English
- **Real-time Chat**: WebSocket-based conversation system

## Tech Stack

- **Frontend**: React 18+, TypeScript, Vite, Mantine UI, Zustand
- **Backend**: FastAPI, SQLAlchemy 2.0, PostgreSQL, Redis
- **AI**: Configurable LLM adapter (Mock/Gemini/OpenAI)
- **Container**: Docker Compose

## Quick Start

1. **Clone and setup**:
   ```bash
   git clone <repo>
   cd smartbot-mvp
   cp .env.example .env
   ```

2. **Start development environment**:
   ```bash
   make dev
   ```

3. **Access the application**:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Development Commands

```bash
# Start development environment
make dev

# Format code
make fmt

# Lint code
make lint

# Run tests
make test

# Apply database migrations
make migrate
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
# Database
POSTGRES_HOST=postgres
POSTGRES_DB=smartbot
POSTGRES_USER=smartbot
POSTGRES_PASSWORD=smartbot

# Redis
REDIS_URL=redis://redis:6379/0

# Security
SECRET_KEY=change-me-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=14

# CORS
CORS_ORIGINS=http://localhost:5173

# AI Configuration
USE_LLM=false
GEMINI_API_KEY=
OPENAI_API_KEY=
```

## Demo Flow

### 1. Candidate Journey
1. Visit http://localhost:5173
2. Submit resume (text or form)
3. Start chat with AI bot
4. Answer clarifying questions
5. Get matched with relevant vacancies

### 2. Employer Journey
1. Login at http://localhost:5173/employer
2. Create job vacancy
3. View scored candidates
4. Review chat transcripts
5. Make hiring decisions

### 3. Widget Integration
```html
<script src="http://localhost:5173/widget.js"></script>
<smartbot-widget 
  vacancy-id="123" 
  candidate-id="456"
  data-locale="en">
</smartbot-widget>
```

## API Documentation

- **OpenAPI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

- `POST /api/v1/auth/login` - User authentication
- `POST /api/v1/candidates` - Submit candidate profile
- `POST /api/v1/vacancies` - Create job vacancy
- `POST /api/v1/match/start` - Start matching process
- `WS /chat/{dialog_id}` - Real-time chat
- `POST /api/v1/score/compute` - Calculate match score

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   (PostgreSQL)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Widget        │    │   Redis         │    │   AI Service    │
│   (Web Comp)    │    │   (Sessions)    │    │   (LLM/Mock)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Testing

```bash
# Backend tests
cd backend && pytest

# Frontend tests
cd frontend && npm test
```

## Deployment

```bash
# Production build
docker-compose -f deploy/docker-compose.yml up -d
```

## Contributing

1. Follow the code style (black, isort, eslint, prettier)
2. Write tests for new features
3. Update documentation
4. Use conventional commits

## License

MIT
