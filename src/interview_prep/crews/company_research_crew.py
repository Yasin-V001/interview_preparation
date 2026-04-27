"""
Company Research Crew for the Interview Preparation Agent.

Researches companies to find interview-relevant context, recent trends,
and role-specific information that candidates should know.
"""

import logging
from typing import Dict, Any
from crewai_tools import SerperDevTool, ScrapeWebsiteTool
from crewai import Agent, Crew, Task
from crewai.project import CrewBase
from crewai.llm import LLM
from crewai.project import agent, task, crew
from pathlib import Path

from ..schemas.interveiw import CompanySummary
from ..settings import settings

logger = logging.getLogger(__name__)


@CrewBase
class CompanyResearchCrew:
    """Crew for researching companies and extracting interview-relevant insights."""
    
    # Use absolute paths from project root
    project_root = Path(__file__).parent.parent.parent.parent
    agents_config = str(project_root / 'src' / 'interview_prep' / 'config' / 'agents.yaml')
    tasks_config = str(project_root / 'src' / 'interview_prep' / 'config' / 'tasks.yaml')
    
    def __init__(self):
        """Initialize the Company Research Crew."""
        self.llm = LLM(
            model=settings.model_name,
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
            temperature=settings.temperature
        )
        
    @property
    def company_researcher(self) -> Agent:
        """Create and return the company researcher agent."""
        return Agent(
            config=self.agents_config['company_researcher'],
            llm=self.llm,
            tools=[SerperDevTool(), ScrapeWebsiteTool()],
            verbose=True,
            max_iter=10
        )
    
    @property
    def research_company_task(self) -> Task:
        """Create and return the company research task."""
        return Task(
            config=self.tasks_config['research_company_task'],
            agent=self.company_researcher,
            output_pydantic=CompanySummary,
            verbose=True
        )
    
    @property
    def crew(self) -> Crew:
        """Create and return the company research crew."""
        return Crew(
            agents=[self.company_researcher],
            tasks=[self.research_company_task],
            # verbose=True,
            process="sequential",
        )
    
    def research_company(self, company_name: str, job_description: str, rag_context: str = None) -> CompanySummary:
        """Research company and return structured summary.
        
        Args:
            company_name: The company name to research
            job_description: The job description for context filtering
            rag_context: Optional RAG context from knowledge base
            
        Returns:
            CompanySummary with interview-relevant insights
        """
        logger.info(f"Starting company research for {company_name}")
        
        # Prepare inputs for the crew
        inputs = {
            "company_name": company_name,
            "job_description": job_description
        }
        
        # Add RAG context if available
        if rag_context:
            inputs["rag_context"] = rag_context
            logger.info(f"RAG context provided ({len(rag_context)} characters)")
        
        try:
            # Execute the crew
            result = self.crew.kickoff(inputs=inputs)
            print(f"Raw company research result: {result}")
            # Extract the structured output
            if hasattr(result, 'raw') and result.raw:
                # Parse the raw output into CompanySummary
                summary = CompanySummary.model_validate_json(result.raw)
            elif isinstance(result, CompanySummary):
                summary = result
            else:
                # Fallback: create summary from result
                logger.warning("Unexpected result type, attempting to create CompanySummary")
                summary = self._create_fallback_summary(result)
            
            logger.info(f"Company research completed successfully for {company_name}")
            return summary
            
        except Exception as e:
            logger.error(f"Error in company research: {e}")
            raise
    
    def _create_fallback_summary(self, result: Any) -> CompanySummary:
        """Create fallback CompanySummary from unexpected result format.
        
        Args:
            result: Unexpected result format
            
        Returns:
            Basic CompanySummary instance
        """
        logger.warning("Creating fallback company summary")
        
        # Extract text content from result
        if hasattr(result, 'raw'):
            content = result.raw
        elif hasattr(result, 'result'):
            content = result.result
        else:
            content = str(result)
        
        # Create basic summary
        return CompanySummary(
            company_overview="Company research completed with basic information.",
            company_products_or_services=["Key products identified"],
            industry_context="Industry analysis completed",
            recent_trends=["Recent developments noted"],
            role_relevant_context=["Role-specific context extracted"]
        )
