"""
Service layer for interview preparation.

Wraps the CrewAI workflow and provides a clean interface for the API layer.
"""

import asyncio
import logging

from ...flow import InterviewPrepFlow
from ...models import InterviewPrepState, InterviewSummary
from ..schemas import InterviewPrepSummary

logger = logging.getLogger(__name__)


class InterviewPrepService:
    """Service for running interview preparation workflow."""

    def __init__(self):
        """Initialize the interview preparation service."""
        logger.info("InterviewPrepService initialized")

    async def run_interview_prep(
        self,
        resume_text: str,
        job_description: str,
        company_name: str
    ) -> InterviewPrepSummary:
        """Run the interview preparation workflow.

        Args:
            resume_text: Candidate's resume text
            job_description: Job description text
            company_name: Company name

        Returns:
            InterviewPrepSummary with structured interview preparation insights

        Raises:
            ValueError: If workflow execution fails
        """
        logger.info(f"Starting interview preparation for {company_name}")

        try:
            # Run the synchronous CrewAI flow in a thread pool to avoid blocking
            loop = asyncio.get_running_loop()
            
            def execute_flow():
                # Initialize the flow with inputs
                initial_state = InterviewPrepState(
                    resume_text=resume_text,
                    job_description=job_description,
                    company_name=company_name
                )

                flow = InterviewPrepFlow()

                # Execute the flow
                logger.info("Executing interview preparation pipeline")
                flow.kickoff(inputs=initial_state.model_dump())

                # Get the final summary
                final_summary = flow.get_final_summary()

                if not final_summary:
                    raise ValueError("Failed to generate interview summary")

                return final_summary

            final_summary = await loop.run_in_executor(None, execute_flow)

            # Convert to API schema
            api_summary = self._convert_to_api_schema(final_summary)

            logger.info("Interview preparation completed successfully")
            return api_summary

        except Exception as e:
            logger.error(f"Error in interview preparation service: {e}")
            raise ValueError(f"Interview preparation failed: {str(e)}")

    def _convert_to_api_schema(self, summary: InterviewSummary) -> InterviewPrepSummary:
        """Convert internal InterviewSummary to API schema.

        Args:
            summary: Internal InterviewSummary model

        Returns:
            InterviewPrepSummary for API response
        """
        return InterviewPrepSummary(
            candidate_profile_summary=summary.candidate_profile_summary,
            role_summary=summary.role_summary,
            company_summary=summary.company_summary,
            company_recent_trends=summary.recent_company_trends,
            resume_role_fit=summary.candidate_role_fit,
            likely_interview_questions=summary.likely_questions,
            strong_talking_points=summary.suggested_talking_points,
            risk_areas_or_gaps=summary.risks_or_gaps_to_prepare_for,
            recommended_answer_strategy=summary.candidate_company_fit_context,
            final_interview_brief=summary.final_prompt_summary
        )
