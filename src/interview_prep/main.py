"""
Main entry point for the Interview Preparation Agent.

Provides a simple command-line interface for running the interview
preparation pipeline with sample or custom inputs.
Also provides FastAPI endpoints for web access.
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .settings import settings
from .routes.knowledge import knowledge_router
from .routes.interview import interview_router

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# FastAPI Application
app = FastAPI(
    title="Interview Preparation Agent API",
    description="API for interview preparation using CrewAI Flow",
    version="0.1.0"
)

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(knowledge_router, prefix="/api/knowledge", tags=["knowledge"])
app.include_router(interview_router, prefix="/api/interview-prep", tags=["interview"])


@app.get("/api/health")
async def health_check():
    """Health check endpoint to verify API is running."""
    return {"status": "healthy", "service": "interview-prep-agent"}



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

