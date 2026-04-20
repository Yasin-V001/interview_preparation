"""
Company research tool abstraction for the Interview Preparation Agent.

Provides a clean interface for company research that can be easily extended
with real search integrations while maintaining a consistent API.
"""

import logging
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod

from ..settings import settings

logger = logging.getLogger(__name__)


class CompanyResearchTool(ABC):
    """Abstract base class for company research tools."""
    
    @abstractmethod
    def search_company_context(self, company_name: str, job_description: str) -> Dict[str, Any]:
        """Search for company context relevant to interview preparation.
        
        Args:
            company_name: Name of the company to research
            job_description: Job description to provide context for filtering
            
        Returns:
            Dictionary containing company research data
        """
        pass


class MockCompanyResearchTool(CompanyResearchTool):
    """Mock implementation for MVP development.
    
    Provides realistic mock data structure while allowing easy replacement
    with real search implementations.
    """
    
    def search_company_context(self, company_name: str, job_description: str) -> Dict[str, Any]:
        """Mock company research for MVP development.
        
        Args:
            company_name: Name of the company to research
            job_description: Job description for context filtering
            
        Returns:
            Mock company research data in the expected structure
        """
        logger.info(f"Mock researching company: {company_name}")
        
        # Generate mock data based on company name patterns
        mock_data = self._generate_mock_data(company_name, job_description)
        
        logger.info(f"Generated mock research data for {company_name}")
        return mock_data
    
    def _generate_mock_data(self, company_name: str, job_description: str) -> Dict[str, Any]:
        """Generate realistic mock company data.
        
        Args:
            company_name: Company name for personalization
            job_description: Job description for relevance filtering
            
        Returns:
            Mock company research data
        """
        # Extract role context from job description
        role_context = self._extract_role_context(job_description)
        
        # Generate mock data based on company characteristics
        company_type = self._classify_company_type(company_name)
        
        mock_data = {
            "company_overview": f"{company_name} is a leading technology company specializing in innovative solutions for the {role_context['industry']} sector.",
            "company_products_or_services": [
                f"Enterprise {role_context['industry']} solutions",
                "Cloud-based platform services",
                "Data analytics tools",
                "Customer experience platforms"
            ],
            "industry_context": f"The {role_context['industry']} industry is experiencing rapid digital transformation with increasing focus on cloud adoption and data-driven decision making.",
            "recent_trends": [
                f"{company_name} recently announced expansion into new markets",
                "Strong Q3 earnings showing 15% year-over-year growth",
                "New product launch focusing on AI-powered solutions",
                "Strategic partnership with major cloud provider",
                "Increased investment in R&D and talent acquisition"
            ],
            "role_relevant_context": [
                f"The team is growing rapidly, with plans to add 50+ {role_context['role_type']} positions this year",
                "Recent shift to modern technology stack including cloud-native architectures",
                "Focus on scalable, high-performance systems",
                "Cross-functional collaboration between product, engineering, and data teams",
                "Company values innovation and continuous learning"
            ]
        }
        
        return mock_data
    
    def _extract_role_context(self, job_description: str) -> Dict[str, str]:
        """Extract role context from job description for personalization.
        
        Args:
            job_description: Job description text
            
        Returns:
            Dictionary with role context information
        """
        job_lower = job_description.lower()
        
        # Simple keyword-based classification
        if any(keyword in job_lower for keyword in ['software', 'engineer', 'developer', 'programming']):
            role_type = "engineering"
            industry = "software"
        elif any(keyword in job_lower for keyword in ['data', 'analytics', 'scientist', 'analyst']):
            role_type = "data"
            industry = "data analytics"
        elif any(keyword in job_lower for keyword in ['product', 'manager', 'strategy']):
            role_type = "product"
            industry = "technology"
        elif any(keyword in job_lower for keyword in ['design', 'ux', 'ui', 'creative']):
            role_type = "design"
            industry = "digital"
        else:
            role_type = "professional"
            industry = "technology"
        
        return {
            "role_type": role_type,
            "industry": industry
        }
    
    def _classify_company_type(self, company_name: str) -> str:
        """Classify company type based on name patterns.
        
        Args:
            company_name: Company name to classify
            
        Returns:
            Company type classification
        """
        name_lower = company_name.lower()
        
        if any(keyword in name_lower for keyword in ['tech', 'software', 'systems', 'digital']):
            return "technology"
        elif any(keyword in name_lower for keyword in ['data', 'analytics', 'intelligence']):
            return "data"
        elif any(keyword in name_lower for keyword in ['cloud', 'platform']):
            return "cloud"
        else:
            return "technology"


class SerperCompanyResearchTool(CompanyResearchTool):
    """Real implementation using Serper search API.
    
    This is a placeholder for future integration with real search capabilities.
    Uncomment and implement when ready to add real search functionality.
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        # TODO: Initialize Serper client when implementing real search
    
    def search_company_context(self, company_name: str, job_description: str) -> Dict[str, Any]:
        """Real company research using Serper search API.
        
        Args:
            company_name: Name of the company to research
            job_description: Job description for context filtering
            
        Returns:
            Company research data from real search results
        """
        # TODO: Implement real search using Serper API
        # 1. Search for company overview and recent news
        # 2. Search for company products/services
        # 3. Search for industry context and trends
        # 4. Filter results based on job description relevance
        # 5. Structure results in expected format
        
        logger.warning("SerperCompanyResearchTool not implemented yet - falling back to mock")
        mock_tool = MockCompanyResearchTool()
        return mock_tool.search_company_context(company_name, job_description)


def get_company_research_tool() -> CompanyResearchTool:
    """Factory function to get the appropriate company research tool.
    
    Returns:
        Configured company research tool instance
    """
    # Check if we have real search API keys configured
    if settings.serper_api_key:
        logger.info("Using SerperCompanyResearchTool (when implemented)")
        # TODO: Return real tool when implemented
        # return SerperCompanyResearchTool(api_key=settings.serper_api_key)
    
    # Default to mock tool for MVP
    logger.info("Using MockCompanyResearchTool")
    return MockCompanyResearchTool()
