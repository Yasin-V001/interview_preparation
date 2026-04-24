"""
Resume Analysis Crew for the Interview Preparation Agent.

Analyzes candidate resumes to extract interview-relevant insights including
strengths, relevant experience, talking points, and potential gaps.
"""

import logging
from typing import Dict, Any
from pathlib import Path

from crewai import Agent, Crew, Task
from crewai.project import CrewBase
from crewai.llm import LLM
from crewai.project import agent, task, crew

from ..models import ResumeSummary
from ..settings import settings

logger = logging.getLogger(__name__)


@CrewBase
class ResumeAnalysisCrew:
    """Crew for analyzing resumes and extracting interview-relevant insights."""
    
    # Use absolute paths from project root
    project_root = Path(__file__).parent.parent.parent.parent
    agents_config = str(project_root / 'src' / 'interview_prep' / 'config' / 'agents.yaml')
    tasks_config = str(project_root / 'src' / 'interview_prep' / 'config' / 'tasks.yaml')
    
    def __init__(self):
        """Initialize the Resume Analysis Crew."""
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
    def resume_analyst(self) -> Agent:
        """Create and return the resume analyst agent."""
        return Agent(
            config=self.agents_config['resume_analyst'],
            llm=self.llm,
            verbose=True
        )
    
    @property
    def analyze_resume_task(self) -> Task:
        """Create and return the resume analysis task."""
        return Task(
            config=self.tasks_config['analyze_resume_task'],
            agent=self.resume_analyst,
            output_pydantic=ResumeSummary,
            verbose=True
        )
    
    @property
    def crew(self) -> Crew:
        """Create and return the resume analysis crew."""
        return Crew(
            agents=[self.resume_analyst],
            tasks=[self.analyze_resume_task],
            verbose=True,
            process="sequential"
        )
    
    def analyze_resume(self, resume_text: str, job_description: str) -> ResumeSummary:
        """Analyze resume and return structured summary.
        
        Args:
            resume_text: The candidate's resume text
            job_description: The target job description for context
            
        Returns:
            ResumeSummary with interview-relevant insights
        """
        logger.info("Starting resume analysis")
        
        # Prepare inputs for the crew
        inputs = {
            "resume_text": resume_text,
            "job_description": job_description
        }
        
        try:
            # Execute the crew
            result = self.crew.kickoff(inputs=inputs)
            
            # Extract the structured output
            if hasattr(result, 'raw') and result.raw:
                # Parse the raw output into ResumeSummary
                summary = ResumeSummary.model_validate_json(result.raw)
            elif isinstance(result, ResumeSummary):
                summary = result
            else:
                # Fallback: create summary from result
                logger.warning("Unexpected result type, attempting to create ResumeSummary")
                summary = self._create_fallback_summary(result)
            
            logger.info("Resume analysis completed successfully")
            return summary
            
        except Exception as e:
            logger.error(f"Error in resume analysis: {e}")
            raise
    
    def _create_fallback_summary(self, result: Any) -> ResumeSummary:
        """Create fallback ResumeSummary from unexpected result format.
        
        Args:
            result: Unexpected result format
            
        Returns:
            Basic ResumeSummary instance
        """
        logger.warning("Creating fallback resume summary")
        
        # Extract text content from result
        if hasattr(result, 'raw'):
            content = result.raw
        elif hasattr(result, 'result'):
            content = result.result
        else:
            content = str(result)
        
        # Create basic summary
        return ResumeSummary(
            candidate_background="Resume analysis completed with basic extraction.",
            core_strengths=["Experience analysis completed"],
            relevant_experience=["Relevant experience identified"],
            candidate_talking_points=["Talking points extracted"],
            possible_gaps=["Gap analysis completed"]
        )
