"""
Tests for the InterviewPrepFlow orchestration.

Validates flow execution, state management, and error handling.
"""

import pytest
from unittest.mock import Mock, patch

from interview_prep.flow import InterviewPrepFlow
from interview_prep.models import InterviewPrepState, ResumeSummary, JDSummary, CompanySummary, InterviewSummary


class TestInterviewPrepFlow:
    """Test cases for InterviewPrepFlow."""
    
    def test_flow_initialization(self):
        """Test flow initialization with all crews."""
        flow = InterviewPrepFlow()
        
        assert flow.resume_crew is not None
        assert flow.jd_crew is not None
        assert flow.company_crew is not None
        assert flow.synthesis_crew is not None
        assert flow.state is not None
    
    def test_prepare_inputs_success(self):
        """Test successful input preparation."""
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="  Sample resume text  ",
            job_description="  Sample job description  ",
            company_name="  Sample Company  "
        )
        
        result = flow.prepare_inputs()
        
        assert result.resume_text == "Sample resume text"
        assert result.job_description == "Sample job description"
        assert result.company_name == "Sample Company"
        assert len(result.resume_text) > 0
        assert len(result.job_description) > 0
        assert len(result.company_name) > 0
    
    def test_prepare_inputs_empty_resume(self):
        """Test input preparation with empty resume."""
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="",
            job_description="Sample job description",
            company_name="Sample Company"
        )
        
        with pytest.raises(ValueError, match="Resume text is required"):
            flow.prepare_inputs()
    
    def test_prepare_inputs_empty_job_description(self):
        """Test input preparation with empty job description."""
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="",
            company_name="Sample Company"
        )
        
        with pytest.raises(ValueError, match="Job description is required"):
            flow.prepare_inputs()
    
    def test_prepare_inputs_empty_company_name(self):
        """Test input preparation with empty company name."""
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample job description",
            company_name=""
        )
        
        with pytest.raises(ValueError, match="Company name is required"):
            flow.prepare_inputs()
    
    @patch('src.interview_prep.crews.resume_analysis_crew.ResumeAnalysisCrew.analyze_resume')
    def test_analyze_resume_success(self, mock_analyze):
        """Test successful resume analysis."""
        # Mock the crew response
        mock_summary = ResumeSummary(
            candidate_background="Test background",
            core_strengths=["Python"],
            relevant_experience=["Senior role"],
            candidate_talking_points=["Leadership"],
            possible_gaps=["Management"]
        )
        mock_analyze.return_value = mock_summary
        
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample job description",
            company_name="Sample Company"
        )
        
        result = flow.analyze_resume()
        
        assert result.resume_summary is not None
        assert result.resume_summary.candidate_background == "Test background"
        assert "Python" in result.resume_summary.core_strengths
        mock_analyze.assert_called_once_with(
            resume_text="Sample resume",
            job_description="Sample job description"
        )
    
    @patch('src.interview_prep.crews.jd_analysis_crew.JDAnalysisCrew.analyze_job_description')
    def test_analyze_jd_success(self, mock_analyze):
        """Test successful job description analysis."""
        # Mock the crew response
        mock_summary = JDSummary(
            role_title="Senior Engineer",
            must_have_skills=["Python"],
            nice_to_have_skills=["AWS"],
            responsibilities=["Build systems"],
            hidden_expectations=["Leadership"],
            interview_focus_areas=["Technical"]
        )
        mock_analyze.return_value = mock_summary
        
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample job description",
            company_name="Sample Company"
        )
        
        result = flow.analyze_jd()
        
        assert result.jd_summary is not None
        assert result.jd_summary.role_title == "Senior Engineer"
        assert "Python" in result.jd_summary.must_have_skills
        mock_analyze.assert_called_once_with(
            job_description="Sample job description",
            company_name="Sample Company"
        )
    
    @patch('src.interview_prep.crews.company_research_crew.CompanyResearchCrew.research_company')
    def test_research_company_success(self, mock_research):
        """Test successful company research."""
        # Mock the crew response
        mock_summary = CompanySummary(
            company_overview="Tech company",
            company_products_or_services=["Cloud platform"],
            industry_context="Cloud computing",
            recent_trends=["Growth"],
            role_relevant_context=["Engineering team"]
        )
        mock_research.return_value = mock_summary
        
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample job description",
            company_name="Sample Company"
        )
        
        result = flow.research_company()
        
        assert result.company_summary is not None
        assert result.company_summary.company_overview == "Tech company"
        assert "Cloud platform" in result.company_summary.company_products_or_services
        mock_research.assert_called_once_with(
            company_name="Sample Company",
            job_description="Sample job description"
        )
    
    @patch('src.interview_prep.crews.summary_synthesis_crew.SummarySynthesisCrew.synthesize_summary')
    def test_synthesize_summary_success(self, mock_synthesize):
        """Test successful summary synthesis."""
        # Setup state with all required summaries
        resume_summary = ResumeSummary(candidate_background="Test background")
        jd_summary = JDSummary(role_title="Test Role")
        company_summary = CompanySummary(
            company_overview="Test Company",
            industry_context="Test Industry"
        )
        
        # Mock the synthesis response
        mock_final = InterviewSummary(
            candidate_profile_summary="Strong candidate",
            role_summary="Senior role",
            company_summary="Growing company",
            candidate_role_fit="Good fit",
            candidate_company_fit_context="Cultural alignment",
            final_prompt_summary="Well-qualified candidate"
        )
        mock_synthesize.return_value = mock_final
        
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample job description",
            company_name="Sample Company",
            resume_summary=resume_summary,
            jd_summary=jd_summary,
            company_summary=company_summary
        )
        
        result = flow.synthesize_summary()
        
        assert result.interview_summary is not None
        assert result.interview_summary.candidate_profile_summary == "Strong candidate"
        mock_synthesize.assert_called_once_with(
            resume_summary=resume_summary,
            jd_summary=jd_summary,
            company_summary=company_summary
        )
    
    def test_synthesize_summary_missing_resume(self):
        """Test synthesis with missing resume summary."""
        jd_summary = JDSummary(role_title="Test Role")
        company_summary = CompanySummary(
            company_overview="Test Company",
            industry_context="Test Industry"
        )
        
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample job description",
            company_name="Sample Company",
            resume_summary=None,  # Missing
            jd_summary=jd_summary,
            company_summary=company_summary
        )
        
        with pytest.raises(ValueError, match="Resume analysis not completed"):
            flow.synthesize_summary()
    
    def test_synthesize_summary_missing_jd(self):
        """Test synthesis with missing JD summary."""
        resume_summary = ResumeSummary(candidate_background="Test background")
        company_summary = CompanySummary(
            company_overview="Test Company",
            industry_context="Test Industry"
        )
        
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample job description",
            company_name="Sample Company",
            resume_summary=resume_summary,
            jd_summary=None,  # Missing
            company_summary=company_summary
        )
        
        with pytest.raises(ValueError, match="Job description analysis not completed"):
            flow.synthesize_summary()
    
    def test_synthesize_summary_missing_company(self):
        """Test synthesis with missing company summary."""
        resume_summary = ResumeSummary(candidate_background="Test background")
        jd_summary = JDSummary(role_title="Test Role")
        
        flow = InterviewPrepFlow()
        flow.state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample job description",
            company_name="Sample Company",
            resume_summary=resume_summary,
            jd_summary=jd_summary,
            company_summary=None  # Missing
        )
        
        with pytest.raises(ValueError, match="Company research not completed"):
            flow.synthesize_summary()
    
    def test_get_final_summary_available(self):
        """Test getting final summary when available."""
        final_summary = InterviewSummary(
            candidate_profile_summary="Test profile",
            role_summary="Test role",
            company_summary="Test company",
            candidate_role_fit="Test fit",
            candidate_company_fit_context="Test context",
            final_prompt_summary="Test summary"
        )
        
        flow = InterviewPrepFlow()
        flow.state.interview_summary = final_summary
        
        result = flow.get_final_summary()
        
        assert result is not None
        assert result.candidate_profile_summary == "Test profile"
    
    def test_get_final_summary_not_available(self):
        """Test getting final summary when not available."""
        flow = InterviewPrepFlow()
        flow.state.interview_summary = None
        
        result = flow.get_final_summary()
        
        assert result is None
