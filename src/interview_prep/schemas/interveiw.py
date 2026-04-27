"""
Pydantic models for structured outputs across the interview preparation pipeline.

These models serve as contracts between different stages of the flow, ensuring
type safety and clear data structures.
"""

from typing import Optional
from pydantic import BaseModel, Field


class ResumeSummary(BaseModel):
    """Structured output from resume analysis.

    Focuses on interview-relevant insights: what to highlight, what gaps exist,
    and how to position the candidate's background.
    """

    candidate_background: str = Field(
        ...,
        description="Brief summary of the candidate's professional background and trajectory."
    )
    core_strengths: list[str] = Field(
        default_factory=list,
        description="Key strengths that differentiate this candidate."
    )
    relevant_experience: list[str] = Field(
        default_factory=list,
        description="Experience most relevant to the target role."
    )
    candidate_talking_points: list[str] = Field(
        default_factory=list,
        description="Specific talking points the candidate should emphasize in interviews."
    )
    possible_gaps: list[str] = Field(
        default_factory=list,
        description="Potential gaps or weaknesses that may come up in interviews."
    )


class JDSummary(BaseModel):
    """Structured output from job description analysis.

    Extracts both explicit requirements and implicit expectations to prepare
    the candidate for what will actually be evaluated.
    """

    role_title: str = Field(
        ...,
        description="The title of the role as extracted from the job description."
    )
    must_have_skills: list[str] = Field(
        default_factory=list,
        description="Non-negotiable skills required for the role."
    )
    nice_to_have_skills: list[str] = Field(
        default_factory=list,
        description="Skills that would strengthen the candidacy but are not strictly required."
    )
    responsibilities: list[str] = Field(
        default_factory=list,
        description="Key responsibilities the candidate will be expected to handle."
    )
    hidden_expectations: list[str] = Field(
        default_factory=list,
        description="Implicit expectations not explicitly stated but likely required."
    )
    interview_focus_areas: list[str] = Field(
        default_factory=list,
        description="Areas the interview is likely to focus on based on the JD."
    )


class CompanySummary(BaseModel):
    """Structured output from company research.

    Filters for interview-relevant context: what the candidate should know
    about the company to demonstrate informed interest and fit.
    """

    company_overview: str = Field(
        ...,
        description="Brief overview of the company and its position in the market."
    )
    company_products_or_services: list[str] = Field(
        default_factory=list,
        description="Key products or services the company offers."
    )
    industry_context: str = Field(
        ...,
        description="The industry landscape and where the company fits within it."
    )
    recent_trends: list[str] = Field(
        default_factory=list,
        description="Recent company developments, news, or trends relevant to interviews."
    )
    role_relevant_context: list[str] = Field(
        default_factory=list,
        description="Company context specifically relevant to the target role."
    )
    key_leadership: list[str] = Field(
        default_factory=list,
        description="Key leadership information including CEO, CTO, and other executives."
    )


class InterviewSummary(BaseModel):
    """Final structured interview preparation summary.

    Synthesizes all prior analyses into a comprehensive interview prep brief
    that the candidate can use to prepare effectively.
    """

    candidate_profile_summary: str = Field(
        ...,
        description="High-level summary of the candidate's profile and positioning."
    )
    role_summary: str = Field(
        ...,
        description="Summary of what the role entails and what success looks like."
    )
    company_summary: str = Field(
        ...,
        description="Summary of the company and why it matters for this role."
    )
    recent_company_trends: list[str] = Field(
        default_factory=list,
        description="Recent company developments the candidate should be aware of."
    )
    candidate_role_fit: str = Field(
        ...,
        description="Assessment of how well the candidate fits the role requirements."
    )
    candidate_company_fit_context: str = Field(
        ...,
        description="Context on how the candidate's background aligns with company direction."
    )
    likely_interview_focus_areas: list[str] = Field(
        default_factory=list,
        description="Specific areas the interview will likely probe deeply."
    )
    likely_questions: list[str] = Field(
        default_factory=list,
        description="Questions the candidate should expect to answer."
    )
    suggested_talking_points: list[str] = Field(
        default_factory=list,
        description="Specific points the candidate should prepare to discuss."
    )
    risks_or_gaps_to_prepare_for: list[str] = Field(
        default_factory=list,
        description="Risks or gaps the candidate should have prepared responses for."
    )
    final_prompt_summary: str = Field(
        ...,
        description="A concise, prompt-ready summary paragraph for quick reference."
    )


class InterviewPrepState(BaseModel):
    """Shared state for the InterviewPrepFlow.

    Holds all inputs and intermediate results throughout the pipeline.
    Uses Optional fields to represent state progression.
    """

    resume_text: str = Field(default="", description="Raw resume text input.")
    job_description: str = Field(default="", description="Raw job description input.")
    company_name: str = Field(default="", description="Company name input.")
    session_id: Optional[str] = Field(default=None, description="Optional session ID for RAG context.")

    resume_summary: Optional[ResumeSummary] = Field(
        default=None, description="Output from resume analysis stage."
    )
    jd_summary: Optional[JDSummary] = Field(
        default=None, description="Output from job description analysis stage."
    )
    company_summary: Optional[CompanySummary] = Field(
        default=None, description="Output from company research stage."
    )
    interview_summary: Optional[InterviewSummary] = Field(
        default=None, description="Final synthesized interview preparation summary."
    )
    rag_context: Optional[str] = Field(
        default=None, description="Retrieved context from RAG knowledge base."
    )


class InterviewPrepRequest(BaseModel):
    """Request model for interview preparation API endpoint."""

    resume_text: str = Field(..., description="Resume text content.")
    job_description: str = Field(..., description="Job description text.")
    company_name: str = Field(..., description="Company name.")
    session_id: Optional[str] = Field(None, description="Optional session ID for RAG context retrieval.")


class InterviewPrepResponse(BaseModel):
    """Response model for interview preparation API endpoint."""

    status: str = Field(..., description="Status of the request (success/error).")
    summary: dict = Field(..., description="Interview preparation summary data.")
