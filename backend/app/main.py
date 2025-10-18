"""
SmartBot MVP Backend Application
FastAPI application with WebSocket support for real-time chat
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import settings
from app.core.database import create_tables
from app.api import auth, candidates, chat, employer, match, score, vacancies
from app.ws import chat_websocket


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager"""
    # Startup
    await create_tables()
    yield
    # Shutdown
    pass


# Create FastAPI application
app = FastAPI(
    title="SmartBot API",
    description="AI-powered recruitment platform API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ORIGINS],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "frontend", "backend"]
)

# Include API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(candidates.router, prefix="/api/v1", tags=["Candidates"])
app.include_router(vacancies.router, prefix="/api/v1", tags=["Vacancies"])
app.include_router(match.router, prefix="/api/v1/match", tags=["Matching"])
app.include_router(score.router, prefix="/api/v1/score", tags=["Scoring"])
app.include_router(employer.router, prefix="/api/v1/employer", tags=["Employer"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])

# WebSocket endpoint
app.add_websocket_route("/chat/{dialog_id}", chat_websocket.websocket_endpoint)


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "SmartBot API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
