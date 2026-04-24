"""
FastAPI application for interview preparation.

Provides REST API endpoints for the interview preparation workflow.
"""

import logging
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import InterviewPrepRequest, InterviewPrepResponse, HealthResponse
from .services.interview_prep_service import InterviewPrepService
from ..settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global service instance
interview_prep_service = InterviewPrepService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for the FastAPI app."""
    logger.info("Starting Interview Preparation API")
    yield
    logger.info("Shutting down Interview Preparation API")


# Create FastAPI app
app = FastAPI(
    title="Interview Preparation API",
    description="API for interview preparation using CrewAI",
    version="1.0.0",
    lifespan=lifespan
)

# Build CORS origins from env while preserving sane local defaults
default_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
cors_origins: List[str] = []
if settings.frontend_url:
    cors_origins.extend([origin.strip() for origin in settings.frontend_url.split(",") if origin.strip()])
if not cors_origins:
    cors_origins = default_origins

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="ok")


@app.post("/api/interview-prep", response_model=InterviewPrepResponse)
async def interview_prep(request: InterviewPrepRequest):
    """Run interview preparation workflow.

    Args:
        request: InterviewPrepRequest with resume, job description, and company

    Returns:
        InterviewPrepResponse with structured interview preparation summary

    Raises:
        HTTPException: If workflow execution fails
    """
    try:
        logger.info(f"Received interview prep request for company: {request.company_name}")

        # Run the interview preparation workflow
        summary = await interview_prep_service.run_interview_prep(
            resume_text=request.resume_text,
            job_description=request.job_description,
            company_name=request.company_name
        )

        return InterviewPrepResponse(status="completed", summary=summary)

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        logger.error(f"Runtime configuration error: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
