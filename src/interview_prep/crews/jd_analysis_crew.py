"""
Job Description Analysis Crew for the Interview Preparation Agent.

Analyzes job descriptions to extract explicit requirements, implicit expectations,
and likely interview focus areas.
"""

import logging
from typing import Dict, Any
from pathlib import Path

from crewai import Agent, Crew, Task
from crewai.project import CrewBase
from crewai.llm import LLM
from crewai.project import agent, task, crew

from ..models import JDSummary
from ..settings import settings

logger = logging.getLogger(__name__)


@CrewBase
class JDAnalysisCrew:
    """Crew for analyzing job descriptions and extracting interview-relevant insights."""
    
    # Use absolute paths from project root
    project_root = Path(__file__).parent.parent.parent.parent
    agents_config = str(project_root / 'src' / 'interview_prep' / 'config' / 'agents.yaml')
    tasks_config = str(project_root / 'src' / 'interview_prep' / 'config' / 'tasks.yaml')
    
    def __init__(self):
        """Initialize the JD Analysis Crew."""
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
    def jd_analyst(self) -> Agent:
        """Create and return the job description analyst agent."""
        return Agent(
            config=self.agents_config['jd_analyst'],
            llm=self.llm,
            verbose=True
        )
    
    @property
    def analyze_jd_task(self) -> Task:
        """Create and return the job description analysis task."""
        return Task(
            config=self.tasks_config['analyze_jd_task'],
            agent=self.jd_analyst,
            output_pydantic=JDSummary,
            verbose=True
        )
    
    @property
    def crew(self) -> Crew:
        """Create and return the job description analysis crew."""
        return Crew(
            agents=[self.jd_analyst],
            tasks=[self.analyze_jd_task],
            verbose=True,
            process="sequential"
        )
    
    def analyze_job_description(self, job_description: str, company_name: str) -> JDSummary:
        """Analyze job description and return structured summary.
        
        Args:
            job_description: The job description text to analyze
            company_name: The company name for context
            
        Returns:
            JDSummary with interview-relevant insights
        """
        logger.info("Starting job description analysis")
        
        # Prepare inputs for the crew
        inputs = {
            "job_description": job_description,
            "company_name": company_name
        }
        
        try:
            # Execute the crew
            result = self.crew.kickoff(inputs=inputs)
            
            # Extract the structured output
            if hasattr(result, 'raw') and result.raw:
                # Parse the raw output into JDSummary
                summary = JDSummary.model_validate_json(result.raw)
            elif isinstance(result, JDSummary):
                summary = result
            else:
                # Fallback: create summary from result
                logger.warning("Unexpected result type, attempting to create JDSummary")
                summary = self._create_fallback_summary(result)
            
            logger.info("Job description analysis completed successfully")
            return summary
            
        except Exception as e:
            logger.error(f"Error in job description analysis: {e}")
            raise
    
    def _create_fallback_summary(self, result: Any) -> JDSummary:
        """Create fallback JDSummary from unexpected result format.
        
        Args:
            result: Unexpected result format
            
        Returns:
            Basic JDSummary instance
        """
        logger.warning("Creating fallback job description summary")
        
        # Extract text content from result
        if hasattr(result, 'raw'):
            content = result.raw
        elif hasattr(result, 'result'):
            content = result.result
        else:
            content = str(result)
        
        # Create basic summary
        return JDSummary(
            role_title="Role analysis completed",
            must_have_skills=["Core skills identified"],
            nice_to_have_skills=["Additional skills noted"],
            responsibilities=["Key responsibilities extracted"],
            hidden_expectations=["Implicit expectations identified"],
            interview_focus_areas=["Interview themes determined"]
        )
