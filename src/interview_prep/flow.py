"""
Interview Preparation Flow using CrewAI Flow.

Orchestrates the entire interview preparation pipeline with shared state
and parallel execution where appropriate.
"""

import logging

from crewai.flow import Flow
from crewai.flow.flow import listen, start

from .schemas.interveiw import InterviewPrepState, InterviewSummary
from .crews.resume_analysis_crew import ResumeAnalysisCrew
from .crews.jd_analysis_crew import JDAnalysisCrew
from .crews.company_research_crew import CompanyResearchCrew
from .crews.summary_synthesis_crew import SummarySynthesisCrew
from .utils import validate_input, clean_text
from .rag.service import RAGService
from .settings import settings

logger = logging.getLogger(__name__)


class InterviewPrepFlow(Flow[InterviewPrepState]):
    """Main flow for interview preparation pipeline.
    
    Orchestrates input preparation, parallel analysis stages, and final synthesis
    to produce a comprehensive interview preparation summary.
    """
    
    def __init__(self, initial_state: InterviewPrepState = None):
        """Initialize the Interview Preparation Flow.
        
        Args:
            initial_state: Optional initial state for the flow
        """
        super().__init__()
        
        # Set initial state if provided
        if initial_state:
            self._state = initial_state
        
        # Initialize crews
        self.resume_crew = ResumeAnalysisCrew()
        self.jd_crew = JDAnalysisCrew()
        self.company_crew = CompanyResearchCrew()
        self.synthesis_crew = SummarySynthesisCrew()
        
        # Initialize RAG service (lazy)
        self.rag_service = None
        
        logger.info("InterviewPrepFlow initialized with all crews")
    
    def _get_rag_service(self) -> RAGService:
        """Get or create RAG service instance."""
        if self.rag_service is None:
            self.rag_service = RAGService(api_key=settings.openrouter_api_key)
        return self.rag_service
    
    @start()
    def prepare_inputs(self) -> InterviewPrepState:
        """Prepare and validate all inputs.
        
        This is the entry point of the flow. It validates and normalizes
        the input data before passing it to the analysis stages.
        
        Returns:
            Updated state with clean, validated inputs
        """
        logger.info("Starting input preparation")
        
        try:
            # Validate and clean resume text
            if not self.state.resume_text:
                raise ValueError("Resume text is required")
            clean_resume = validate_input(self.state.resume_text, "Resume text")
            
            # Validate and clean job description
            if not self.state.job_description:
                raise ValueError("Job description is required")
            clean_jd = validate_input(self.state.job_description, "Job description")
            
            # Validate and clean company name
            if not self.state.company_name:
                raise ValueError("Company name is required")
            clean_company = clean_text(self.state.company_name)
            if not clean_company:
                raise ValueError("Company name cannot be empty")
            
            # Update state with clean inputs
            self.state.resume_text = clean_resume
            self.state.job_description = clean_jd
            self.state.company_name = clean_company
            
            logger.info("Input preparation completed successfully")
            logger.info(f"Resume length: {len(clean_resume)} characters")
            logger.info(f"Job description length: {len(clean_jd)} characters")
            logger.info(f"Company: {clean_company}")
            
            return self.state
            
        except Exception as e:
            logger.error(f"Error in input preparation: {e}")
            raise
    
    @listen(prepare_inputs)
    def retrieve_rag_context(self) -> InterviewPrepState:
        """Retrieve context from RAG knowledge base if session_id is provided.
        
        This runs in parallel with the analysis stages to gather additional
        context from the knowledge base.
        
        Returns:
            Updated state with RAG context if available
        """
        if not self.state.session_id:
            logger.info("No session_id provided, skipping RAG context retrieval")
            return self.state
        
        logger.info(f"Retrieving RAG context for session {self.state.session_id}")
        
        try:
            rag_service = self._get_rag_service()
            rag_context = rag_service.get_interview_prep_context(
                session_id=self.state.session_id,
                resume_text=self.state.resume_text,
                jd_text=self.state.job_description,
                company_name=self.state.company_name
            )
            
            if rag_context:
                self.state.rag_context = rag_context
                logger.info(f"RAG context retrieved successfully ({len(rag_context)} characters)")
            else:
                logger.info("No RAG context retrieved from knowledge base")
            
            return self.state
            
        except Exception as e:
            logger.warning(f"Error retrieving RAG context: {e}")
            # Continue without RAG context
            return self.state
    
    @listen(prepare_inputs)
    def analyze_resume(self) -> InterviewPrepState:
        """Analyze resume to extract interview-relevant insights.
        
        Runs in parallel with JD analysis and company research after
        input preparation is complete.
        
        Returns:
            Updated state with resume analysis results
        """
        logger.info("Starting resume analysis")
        
        try:
            # Execute resume analysis
            resume_summary = self.resume_crew.analyze_resume(
                resume_text=self.state.resume_text,
                job_description=self.state.job_description
            )
            
            # Store result in state
            self.state.resume_summary = resume_summary
            
            logger.info("Resume analysis completed successfully")
            return self.state
            
        except Exception as e:
            logger.error(f"Error in resume analysis: {e}")
            raise
    
    @listen(prepare_inputs)
    def analyze_jd(self) -> InterviewPrepState:
        """Analyze job description to extract requirements and expectations.
        
        Runs in parallel with resume analysis and company research after
        input preparation is complete.
        
        Returns:
            Updated state with job description analysis results
        """
        logger.info("Starting job description analysis")
        
        try:
            # Execute job description analysis
            jd_summary = self.jd_crew.analyze_job_description(
                job_description=self.state.job_description,
                company_name=self.state.company_name
            )
            
            # Store result in state
            self.state.jd_summary = jd_summary
            
            logger.info("Job description analysis completed successfully")
            return self.state
            
        except Exception as e:
            logger.error(f"Error in job description analysis: {e}")
            raise
    
    @listen(prepare_inputs)
    def research_company(self) -> InterviewPrepState:
        """Research company to find interview-relevant context.
        
        Runs in parallel with resume analysis and JD analysis after
        input preparation is complete.
        
        Returns:
            Updated state with company research results
        """
        logger.info(f"Starting company research for {self.state.company_name}")
        
        try:
            # Execute company research with RAG context if available
            company_summary = self.company_crew.research_company(
                company_name=self.state.company_name,
                job_description=self.state.job_description,
                rag_context=self.state.rag_context
            )
            
            # Store result in state
            self.state.company_summary = company_summary
            print(f"Company research result: {company_summary}")
            
            logger.info("Company research completed successfully")
            return self.state
            
        except Exception as e:
            logger.error(f"Error in company research: {e}")
            raise
    
    @listen(analyze_resume)
    def synthesize_summary_after_resume(self) -> InterviewPrepState:
        """Wait for resume analysis only."""
        pass
    
    @listen(analyze_jd)
    def synthesize_summary_after_jd(self) -> InterviewPrepState:
        """Wait for JD analysis only."""
        pass
    
    @listen(research_company)
    def synthesize_summary(self) -> InterviewPrepState:
        """Synthesize all analyses into comprehensive interview preparation summary.
        
        This method waits for all three analysis branches to complete
        before synthesizing the final interview preparation summary.
        
        Returns:
            Updated state with final interview preparation summary
        """
        logger.info("Starting interview summary synthesis")
        
        try:
            # Verify all analyses are complete
            if not self.state.resume_summary:
                raise ValueError("Resume analysis not completed")
            if not self.state.jd_summary:
                raise ValueError("Job description analysis not completed")
            if not self.state.company_summary:
                raise ValueError("Company research not completed")
            
            # Execute synthesis
            interview_summary = self.synthesis_crew.synthesize_summary(
                resume_summary=self.state.resume_summary,
                jd_summary=self.state.jd_summary,
                company_summary=self.state.company_summary
            )
            
            # Store result in state
            self.state.interview_summary = {"interview_summary": interview_summary,
                                            "company_summary": self.state.company_summary,
                                            "resume_summary": self.state.resume_summary,
                                            "jd_summary": self.state.jd_summary}
            
            logger.info("Interview summary synthesis completed successfully")
            return self.state
            
        except Exception as e:
            logger.error(f"Error in interview summary synthesis: {e}")
            raise
    
    def get_final_summary(self) -> InterviewSummary:
        """Get the final interview preparation summary.
        
        Returns:
            The completed InterviewSummary, or None if not ready
        """
        if self.state.interview_summary:
            return self.state.interview_summary
        else:
            logger.warning("Interview summary not yet available")
            return None
