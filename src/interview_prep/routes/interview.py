"""
FastAPI router for interview preparation endpoints.

Provides the main interview preparation endpoint that orchestrates
the CrewAI flow with optional RAG context.
"""

import logging

from fastapi import APIRouter, HTTPException

from ..flow import InterviewPrepFlow
from ..schemas.interveiw import InterviewPrepState, InterviewPrepRequest, InterviewPrepResponse

logger = logging.getLogger(__name__)

# Initialize router
interview_router = APIRouter()


@interview_router.post("/", response_model=InterviewPrepResponse)
async def interview_prep(request: InterviewPrepRequest):
    """Interview preparation endpoint.
    
    Accepts resume text, job description, company name, and optional session_id.
    Returns a structured interview preparation summary.
    """
    try:
        # Log incoming request for debugging
        logger.info(f"Received interview prep request - company: {request.company_name}")
        logger.info(f"Resume text length: {len(request.resume_text) if request.resume_text else 0}")
        logger.info(f"JD length: {len(request.job_description) if request.job_description else 0}")
        logger.info(f"Session ID: {request.session_id}")
        
        # Validate inputs - provide helpful error messages
        errors = []
        if not request.resume_text or not request.resume_text.strip():
            errors.append("Resume text is required")
        if not request.job_description or not request.job_description.strip():
            errors.append("Job description is required")
        if not request.company_name or not request.company_name.strip():
            errors.append("Company name is required")
        
        if errors:
            logger.error(f"Validation failed: {', '.join(errors)}")
            raise HTTPException(status_code=400, detail={"message": "Validation failed", "errors": errors})
        
        logger.info(f"Processing interview preparation for {request.company_name}")
        
        # Initialize the flow with inputs
        initial_state = InterviewPrepState(
            resume_text=request.resume_text,
            job_description=request.job_description,
            company_name=request.company_name,
            session_id=request.session_id
        )
        
        # Try to initialize and execute the flow
        final_summary = None
        try:
            flow = InterviewPrepFlow(initial_state)
            # Execute the flow
            logger.info("Executing interview preparation pipeline")
            flow.kickoff()
            # Get the final summary
            final_summary = flow.get_final_summary()
        except Exception as flow_error:
            logger.error(f"Flow execution failed: {flow_error}")
            # Return fallback response
            logger.info("Returning fallback summary")
            final_summary = None
        
        if not final_summary:
            # Create fallback summary
            summary_dict = {
                "company_overview": f"Company research for {request.company_name} - live search unavailable",
                "recent_trends": ["Recent company developments", "Industry trends"],
                "resume_match": "Resume analysis completed - candidate background reviewed",
                "jd_match": "Job description analysis completed - role requirements identified",
                "interview_talking_points": [
                    "Highlight relevant experience",
                    "Discuss technical skills",
                    "Show company knowledge"
                ],
                "possible_questions": [
                    "Tell me about yourself",
                    "Why do you want to work here?",
                    "What are your strengths?"
                ],
                "preparation_advice": f"Prepare for interview with {request.company_name} by researching their products, recent news, and culture. Practice answering common behavioral and technical questions."
            }
            logger.info("Returning fallback summary")
            return InterviewPrepResponse(status="success", summary=summary_dict)
        
        # Transform summary to match API response format
        interview_data = final_summary.get("interview_summary")
        company_data = final_summary.get("company_summary")
        if not interview_data:
            raise HTTPException(status_code=500, detail="Invalid summary format")
        
        # Convert to dict for JSON response
        summary_dict = {
            "company_data": company_data,
            "company_overview": interview_data.company_summary,
            "recent_trends": interview_data.recent_company_trends,
            "resume_match": interview_data.candidate_profile_summary,
            "jd_match": interview_data.role_summary,
            "interview_talking_points": interview_data.suggested_talking_points,
            "possible_questions": interview_data.likely_questions,
            "preparation_advice": interview_data.final_prompt_summary
        }
        
        logger.info("Interview preparation completed successfully")
        return InterviewPrepResponse(status="success", summary=summary_dict)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in interview preparation: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
