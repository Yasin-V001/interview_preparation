"""
Smoke tests for all crews in the Interview Preparation Agent.

Validates that crews can be instantiated and have expected structure.
"""

import pytest
from unittest.mock import Mock, patch

from interview_prep.crews.resume_analysis_crew import ResumeAnalysisCrew
from interview_prep.crews.jd_analysis_crew import JDAnalysisCrew
from interview_prep.crews.company_research_crew import CompanyResearchCrew
from interview_prep.crews.summary_synthesis_crew import SummarySynthesisCrew


class TestResumeAnalysisCrew:
    """Smoke tests for ResumeAnalysisCrew."""
    
    def test_crew_initialization(self):
        """Test that ResumeAnalysisCrew can be initialized."""
        crew = ResumeAnalysisCrew()
        
        assert crew is not None
        assert hasattr(crew, 'llm')
        assert hasattr(crew, 'resume_analyst')
        assert hasattr(crew, 'analyze_resume_task')
        assert hasattr(crew, 'crew')
    
    def test_agent_creation(self):
        """Test that resume analyst agent can be created."""
        crew = ResumeAnalysisCrew()
        agent = crew.resume_analyst
        
        assert agent is not None
        assert hasattr(agent, 'role')
        assert hasattr(agent, 'goal')
        assert hasattr(agent, 'backstory')
    
    def test_task_creation(self):
        """Test that resume analysis task can be created."""
        crew = ResumeAnalysisCrew()
        task = crew.analyze_resume_task
        
        assert task is not None
        assert hasattr(task, 'description')
        assert hasattr(task, 'expected_output')
    
    def test_crew_structure(self):
        """Test that crew has proper structure."""
        crew = ResumeAnalysisCrew()
        crew_instance = crew.crew
        
        assert crew_instance is not None
        assert len(crew_instance.agents) == 1
        assert len(crew_instance.tasks) == 1


class TestJDAnalysisCrew:
    """Smoke tests for JDAnalysisCrew."""
    
    def test_crew_initialization(self):
        """Test that JDAnalysisCrew can be initialized."""
        crew = JDAnalysisCrew()
        
        assert crew is not None
        assert hasattr(crew, 'llm')
        assert hasattr(crew, 'jd_analyst')
        assert hasattr(crew, 'analyze_jd_task')
        assert hasattr(crew, 'crew')
    
    def test_agent_creation(self):
        """Test that JD analyst agent can be created."""
        crew = JDAnalysisCrew()
        agent = crew.jd_analyst
        
        assert agent is not None
        assert hasattr(agent, 'role')
        assert hasattr(agent, 'goal')
        assert hasattr(agent, 'backstory')
    
    def test_task_creation(self):
        """Test that JD analysis task can be created."""
        crew = JDAnalysisCrew()
        task = crew.analyze_jd_task
        
        assert task is not None
        assert hasattr(task, 'description')
        assert hasattr(task, 'expected_output')
    
    def test_crew_structure(self):
        """Test that crew has proper structure."""
        crew = JDAnalysisCrew()
        crew_instance = crew.crew
        
        assert crew_instance is not None
        assert len(crew_instance.agents) == 1
        assert len(crew_instance.tasks) == 1


class TestCompanyResearchCrew:
    """Smoke tests for CompanyResearchCrew."""
    
    def test_crew_initialization(self):
        """Test that CompanyResearchCrew can be initialized."""
        crew = CompanyResearchCrew()
        
        assert crew is not None
        assert hasattr(crew, 'llm')
        assert hasattr(crew, 'company_researcher')
        assert hasattr(crew, 'research_company_task')
        assert hasattr(crew, 'crew')
    
    def test_agent_creation(self):
        """Test that company researcher agent can be created."""
        crew = CompanyResearchCrew()
        agent = crew.company_researcher
        
        assert agent is not None
        assert hasattr(agent, 'role')
        assert hasattr(agent, 'goal')
        assert hasattr(agent, 'backstory')
    
    def test_task_creation(self):
        """Test that company research task can be created."""
        crew = CompanyResearchCrew()
        task = crew.research_company_task
        
        assert task is not None
        assert hasattr(task, 'description')
        assert hasattr(task, 'expected_output')
    
    def test_crew_structure(self):
        """Test that crew has proper structure."""
        crew = CompanyResearchCrew()
        crew_instance = crew.crew
        
        assert crew_instance is not None
        assert len(crew_instance.agents) == 1
        assert len(crew_instance.tasks) == 1


class TestSummarySynthesisCrew:
    """Smoke tests for SummarySynthesisCrew."""
    
    def test_crew_initialization(self):
        """Test that SummarySynthesisCrew can be initialized."""
        crew = SummarySynthesisCrew()
        
        assert crew is not None
        assert hasattr(crew, 'llm')
        assert hasattr(crew, 'interview_strategist')
        assert hasattr(crew, 'synthesize_interview_summary_task')
        assert hasattr(crew, 'crew')
    
    def test_agent_creation(self):
        """Test that interview strategist agent can be created."""
        crew = SummarySynthesisCrew()
        agent = crew.interview_strategist
        
        assert agent is not None
        assert hasattr(agent, 'role')
        assert hasattr(agent, 'goal')
        assert hasattr(agent, 'backstory')
    
    def test_task_creation(self):
        """Test that synthesis task can be created."""
        crew = SummarySynthesisCrew()
        task = crew.synthesize_interview_summary_task
        
        assert task is not None
        assert hasattr(task, 'description')
        assert hasattr(task, 'expected_output')
    
    def test_crew_structure(self):
        """Test that crew has proper structure."""
        crew = SummarySynthesisCrew()
        crew_instance = crew.crew
        
        assert crew_instance is not None
        assert len(crew_instance.agents) == 1
        assert len(crew_instance.tasks) == 1


class TestAllCrewsIntegration:
    """Integration tests for all crews together."""
    
    def test_all_crews_can_be_initialized(self):
        """Test that all crews can be initialized without errors."""
        crews = [
            ResumeAnalysisCrew(),
            JDAnalysisCrew(),
            CompanyResearchCrew(),
            SummarySynthesisCrew()
        ]
        
        assert len(crews) == 4
        
        for crew in crews:
            assert crew is not None
            assert hasattr(crew, 'crew')
            assert hasattr(crew, 'llm')
    
    def test_all_crews_have_required_attributes(self):
        """Test that all crews have required attributes."""
        crews = [
            ResumeAnalysisCrew(),
            JDAnalysisCrew(),
            CompanyResearchCrew(),
            SummarySynthesisCrew()
        ]
        
        for crew in crews:
            # Test that crew has agents and tasks
            crew_instance = crew.crew
            assert hasattr(crew_instance, 'agents')
            assert hasattr(crew_instance, 'tasks')
            assert len(crew_instance.agents) > 0
            assert len(crew_instance.tasks) > 0
            
            # Test that agents have required properties
            for agent in crew_instance.agents:
                assert hasattr(agent, 'role')
                assert hasattr(agent, 'goal')
                assert hasattr(agent, 'backstory')
            
            # Test that tasks have required properties
            for task in crew_instance.tasks:
                assert hasattr(task, 'description')
                assert hasattr(task, 'expected_output')
    
    @patch('src.interview_prep.settings.settings.openai_api_key', 'test-key')
    def test_crews_with_mock_settings(self):
        """Test crews can be initialized with mock settings."""
        # This test ensures crews work even when settings are mocked
        crews = [
            ResumeAnalysisCrew(),
            JDAnalysisCrew(),
            CompanyResearchCrew(),
            SummarySynthesisCrew()
        ]
        
        for crew in crews:
            assert crew is not None
            assert crew.llm is not None
