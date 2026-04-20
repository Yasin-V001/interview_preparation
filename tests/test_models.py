"""
Tests for Pydantic models in the Interview Preparation Agent.

Validates model structure, validation, and serialization behavior.
"""

import pytest
from pydantic import ValidationError

from interview_prep.models import (
    ResumeSummary,
    JDSummary, 
    CompanySummary,
    InterviewSummary,
    InterviewPrepState
)


class TestResumeSummary:
    """Test cases for ResumeSummary model."""
    
    def test_resume_summary_creation(self):
        """Test creating a valid ResumeSummary."""
        summary = ResumeSummary(
            candidate_background="Software engineer with 5 years experience",
            core_strengths=["Python", "Cloud Architecture"],
            relevant_experience=["Senior role at tech company"],
            candidate_talking_points=["Led team of 5 engineers"],
            possible_gaps=["No management experience"]
        )
        
        assert summary.candidate_background == "Software engineer with 5 years experience"
        assert len(summary.core_strengths) == 2
        assert "Python" in summary.core_strengths
    
    def test_resume_summary_defaults(self):
        """Test ResumeSummary with default list values."""
        summary = ResumeSummary(
            candidate_background="Test background"
        )
        
        assert summary.core_strengths == []
        assert summary.relevant_experience == []
        assert summary.candidate_talking_points == []
        assert summary.possible_gaps == []
    
    def test_resume_summary_validation(self):
        """Test ResumeSummary validation for required fields."""
        with pytest.raises(ValidationError):
            ResumeSummary()


class TestJDSummary:
    """Test cases for JDSummary model."""
    
    def test_jd_summary_creation(self):
        """Test creating a valid JDSummary."""
        summary = JDSummary(
            role_title="Senior Software Engineer",
            must_have_skills=["Python", "AWS"],
            nice_to_have_skills=["Kubernetes"],
            responsibilities=["Build scalable systems"],
            hidden_expectations=["Leadership potential"],
            interview_focus_areas=["Technical depth", "System design"]
        )
        
        assert summary.role_title == "Senior Software Engineer"
        assert len(summary.must_have_skills) == 2
        assert "Python" in summary.must_have_skills
    
    def test_jd_summary_defaults(self):
        """Test JDSummary with default list values."""
        summary = JDSummary(
            role_title="Test Role"
        )
        
        assert summary.must_have_skills == []
        assert summary.nice_to_have_skills == []
        assert summary.responsibilities == []
        assert summary.hidden_expectations == []
        assert summary.interview_focus_areas == []


class TestCompanySummary:
    """Test cases for CompanySummary model."""
    
    def test_company_summary_creation(self):
        """Test creating a valid CompanySummary."""
        summary = CompanySummary(
            company_overview="Leading cloud technology company",
            company_products_or_services=["Cloud Platform", "Analytics"],
            industry_context="Cloud computing market",
            recent_trends=["Recent IPO", "Product expansion"],
            role_relevant_context=["Growing engineering team"]
        )
        
        assert summary.company_overview == "Leading cloud technology company"
        assert len(summary.company_products_or_services) == 2
        assert "Cloud Platform" in summary.company_products_or_services
    
    def test_company_summary_defaults(self):
        """Test CompanySummary with default list values."""
        summary = CompanySummary(
            company_overview="Test Company",
            industry_context="Test Industry"
        )
        
        assert summary.company_products_or_services == []
        assert summary.recent_trends == []
        assert summary.role_relevant_context == []


class TestInterviewSummary:
    """Test cases for InterviewSummary model."""
    
    def test_interview_summary_creation(self):
        """Test creating a valid InterviewSummary."""
        summary = InterviewSummary(
            candidate_profile_summary="Strong technical candidate",
            role_summary="Senior engineering role",
            company_summary="Tech company in growth phase",
            recent_company_trends=["Recent funding"],
            candidate_role_fit="Good technical alignment",
            candidate_company_fit_context="Fits company culture",
            likely_interview_focus_areas=["System design"],
            likely_questions=["Design a scalable system"],
            suggested_talking_points=["Highlight cloud experience"],
            risks_or_gaps_to_prepare_for=["Limited management experience"],
            final_prompt_summary="Well-qualified candidate with strong technical skills"
        )
        
        assert summary.candidate_profile_summary == "Strong technical candidate"
        assert len(summary.recent_company_trends) == 1
        assert "Recent funding" in summary.recent_company_trends
    
    def test_interview_summary_defaults(self):
        """Test InterviewSummary with default list values."""
        summary = InterviewSummary(
            candidate_profile_summary="Test profile",
            role_summary="Test role",
            company_summary="Test company",
            candidate_role_fit="Test fit",
            candidate_company_fit_context="Test context",
            final_prompt_summary="Test summary"
        )
        
        assert summary.recent_company_trends == []
        assert summary.likely_interview_focus_areas == []
        assert summary.likely_questions == []
        assert summary.suggested_talking_points == []
        assert summary.risks_or_gaps_to_prepare_for == []


class TestInterviewPrepState:
    """Test cases for InterviewPrepState model."""
    
    def test_state_initialization(self):
        """Test creating InterviewPrepState with inputs only."""
        state = InterviewPrepState(
            resume_text="Sample resume",
            job_description="Sample JD",
            company_name="Test Company"
        )
        
        assert state.resume_text == "Sample resume"
        assert state.job_description == "Sample JD"
        assert state.company_name == "Test Company"
        assert state.resume_summary is None
        assert state.jd_summary is None
        assert state.company_summary is None
        assert state.interview_summary is None
    
    def test_state_defaults(self):
        """Test InterviewPrepState with all defaults."""
        state = InterviewPrepState()
        
        assert state.resume_text == ""
        assert state.job_description == ""
        assert state.company_name == ""
        assert state.resume_summary is None
        assert state.jd_summary is None
        assert state.company_summary is None
        assert state.interview_summary is None
    
    def test_state_with_summaries(self):
        """Test InterviewPrepState with populated summaries."""
        resume_summary = ResumeSummary(
            candidate_background="Test background"
        )
        jd_summary = JDSummary(
            role_title="Test Role"
        )
        company_summary = CompanySummary(
            company_overview="Test Company",
            industry_context="Test Industry"
        )
        interview_summary = InterviewSummary(
            candidate_profile_summary="Test profile",
            role_summary="Test role",
            company_summary="Test company",
            candidate_role_fit="Test fit",
            candidate_company_fit_context="Test context",
            final_prompt_summary="Test summary"
        )
        
        state = InterviewPrepState(
            resume_text="Resume",
            job_description="JD",
            company_name="Company",
            resume_summary=resume_summary,
            jd_summary=jd_summary,
            company_summary=company_summary,
            interview_summary=interview_summary
        )
        
        assert state.resume_summary is not None
        assert state.jd_summary is not None
        assert state.company_summary is not None
        assert state.interview_summary is not None
        assert state.resume_summary.candidate_background == "Test background"
        assert state.jd_summary.role_title == "Test Role"


class TestModelSerialization:
    """Test model serialization and deserialization."""
    
    def test_model_dict_conversion(self):
        """Test converting models to dictionaries."""
        summary = ResumeSummary(
            candidate_background="Test background",
            core_strengths=["Python", "AWS"]
        )
        
        summary_dict = summary.model_dump()
        
        assert isinstance(summary_dict, dict)
        assert summary_dict["candidate_background"] == "Test background"
        assert isinstance(summary_dict["core_strengths"], list)
        assert len(summary_dict["core_strengths"]) == 2
    
    def test_model_json_serialization(self):
        """Test JSON serialization of models."""
        summary = JDSummary(
            role_title="Test Role",
            must_have_skills=["Python"]
        )
        
        json_str = summary.model_dump_json()
        
        assert isinstance(json_str, str)
        assert "Test Role" in json_str
        assert "Python" in json_str
    
    def test_model_from_json(self):
        """Test creating models from JSON."""
        summary = InterviewSummary(
            candidate_profile_summary="Test profile",
            role_summary="Test role", 
            company_summary="Test company",
            candidate_role_fit="Test fit",
            candidate_company_fit_context="Test context",
            final_prompt_summary="Test summary"
        )
        
        json_str = summary.model_dump_json()
        restored = InterviewSummary.model_validate_json(json_str)
        
        assert restored.candidate_profile_summary == "Test profile"
        assert restored.role_summary == "Test role"
        assert restored.final_prompt_summary == "Test summary"
