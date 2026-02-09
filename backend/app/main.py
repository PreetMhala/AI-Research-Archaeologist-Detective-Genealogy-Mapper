"""
The Archaeologist - FastAPI Backend

A Semantic Genealogy Engine for AI Research.
Built for the Gemini 3 Hackathon.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core import get_settings
from app.routers import papers_router, graph_router, checkpoint_router, chatbot_router

# Create app
settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    description="A Semantic Genealogy Engine for AI Research",
    version="1.0.0",
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(papers_router)
app.include_router(graph_router)
app.include_router(checkpoint_router)
app.include_router(chatbot_router)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "name": settings.app_name,
        "status": "running",
        "message": "Welcome to The Archaeologist API"
    }


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "gemini_model": settings.gemini_model,
        "debug": settings.debug,
    }
