"""
Pydantic schemas for the FastAPI layer.

These schemas define the request/response contracts for the API endpoints.
"""

from typing import List
from pydantic import BaseModel, Field, field_validator


class InterviewPrepRequest(BaseModel):
    """Request schema for interview preparation endpoint."""

    resume_text: str = Field(..., min_length=1, description="Candidate's resume text")
    job_description: str = Field(..., min_length=1, description="Job description text")
    company_name: str = Field(..., min_length=1, description="Company name")

    @field_validator("resume_text", "job_description", "company_name")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        """Strip leading/trailing whitespace from string fields."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty or whitespace only")
        return v.strip()


class InterviewPrepSummary(BaseModel):
    """Structured interview preparation summary."""

    candidate_profile_summary: str = Field(..., description="High-level summary of the candidate's profile")
    role_summary: str = Field(..., description="Summary of what the role entails")
    company_summary: str = Field(..., description="Summary of the company")
    company_recent_trends: List[str] = Field(default_factory=list, description="Recent company developments")
    resume_role_fit: str = Field(..., description="Assessment of candidate-role fit")
    likely_interview_questions: List[str] = Field(default_factory=list, description="Expected interview questions")
    strong_talking_points: List[str] = Field(default_factory=list, description="Suggested talking points")
    risk_areas_or_gaps: List[str] = Field(default_factory=list, description="Risks or gaps to prepare for")
    recommended_answer_strategy: str = Field(..., description="Recommended answer strategy")
    final_interview_brief: str = Field(..., description="Concise interview brief")


class InterviewPrepResponse(BaseModel):
    """Response schema for interview preparation endpoint."""

    status: str = Field(..., description="Status of the request")
    summary: InterviewPrepSummary = Field(..., description="Interview preparation summary")


class HealthResponse(BaseModel):
    """Response schema for health check endpoint."""

    status: str = Field(..., description="Health status")
