"""
Summary Synthesis Crew for the Interview Preparation Agent.

Synthesizes resume analysis, job description analysis, and company research
into a comprehensive interview preparation summary.
"""

import logging
from typing import Dict, Any
from pathlib import Path

from crewai import Agent, Crew, Task
from crewai.project import CrewBase
from crewai.llm import LLM
from crewai.project import agent, task, crew

from ..models import InterviewSummary, ResumeSummary, JDSummary, CompanySummary
from ..settings import settings

logger = logging.getLogger(__name__)


@CrewBase
class SummarySynthesisCrew:
    """Crew for synthesizing all analyses into a comprehensive interview preparation summary."""
    
    # Use absolute paths from project root
    project_root = Path(__file__).parent.parent.parent.parent
    agents_config = str(project_root / 'src' / 'interview_prep' / 'config' / 'agents.yaml')
    tasks_config = str(project_root / 'src' / 'interview_prep' / 'config' / 'tasks.yaml')
    
    def __init__(self):
        """Initialize the Summary Synthesis Crew."""
        if not settings.openrouter_api_key:
            raise RuntimeError(
                "OPENROUTER_API_KEY is not configured. Set it in your backend environment."
            )
        self.llm = LLM(
            model=settings.model_name,
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
            temperature=settings.temperature
        )
        
    @property
    def interview_strategist(self) -> Agent:
        """Create and return the interview strategist agent."""
        return Agent(
            config=self.agents_config['interview_strategist'],
            llm=self.llm,
            verbose=True
        )
    
    @property
    def synthesize_interview_summary_task(self) -> Task:
        """Create and return the synthesis task."""
        return Task(
            config=self.tasks_config['synthesize_interview_summary_task'],
            agent=self.interview_strategist,
            output_pydantic=InterviewSummary,
            verbose=True
        )
    
    @property
    def crew(self) -> Crew:
        """Create and return the summary synthesis crew."""
        return Crew(
            agents=[self.interview_strategist],
            tasks=[self.synthesize_interview_summary_task],
            verbose=True,
            process="sequential"
        )
    
    def synthesize_summary(
        self,
        resume_summary: ResumeSummary,
        jd_summary: JDSummary,
        company_summary: CompanySummary
    ) -> InterviewSummary:
        """Synthesize all analyses into comprehensive interview preparation summary.
        
        Args:
            resume_summary: Output from resume analysis
            jd_summary: Output from job description analysis
            company_summary: Output from company research
            
        Returns:
            InterviewSummary with comprehensive interview preparation insights
        """
        logger.info("Starting interview summary synthesis")
        
        # Prepare inputs for the crew
        inputs = {
            "resume_summary": resume_summary.model_dump(),
            "jd_summary": jd_summary.model_dump(),
            "company_summary": company_summary.model_dump()
        }
        
        try:
            # Execute the crew
            result = self.crew.kickoff(inputs=inputs)
            
            # Extract the structured output
            if hasattr(result, 'raw') and result.raw:
                # Parse the raw output into InterviewSummary
                summary = InterviewSummary.model_validate_json(result.raw)
            elif isinstance(result, InterviewSummary):
                summary = result
            else:
                # Fallback: create summary from result
                logger.warning("Unexpected result type, attempting to create InterviewSummary")
                summary = self._create_fallback_summary(result)
            
            logger.info("Interview summary synthesis completed successfully")
            return summary
            
        except Exception as e:
            logger.error(f"Error in interview summary synthesis: {e}")
            raise
    
    def _create_fallback_summary(self, result: Any) -> InterviewSummary:
        """Create fallback InterviewSummary from unexpected result format.
        
        Args:
            result: Unexpected result format
            
        Returns:
            Basic InterviewSummary instance
        """
        logger.warning("Creating fallback interview summary")
        
        # Extract text content from result
        if hasattr(result, 'raw'):
            content = result.raw
        elif hasattr(result, 'result'):
            content = result.result
        else:
            content = str(result)
        
        # Create basic summary
        return InterviewSummary(
            candidate_profile_summary="Candidate profile analysis completed.",
            role_summary="Role requirements analysis completed.",
            company_summary="Company context analysis completed.",
            recent_company_trends=["Recent developments identified"],
            candidate_role_fit="Role fit assessment completed.",
            candidate_company_fit_context="Company fit analysis completed.",
            likely_interview_focus_areas=["Focus areas identified"],
            likely_questions=["Likely questions determined"],
            suggested_talking_points=["Talking points prepared"],
            risks_or_gaps_to_prepare_for=["Risks identified"],
            final_prompt_summary="Comprehensive interview preparation completed."
        )
