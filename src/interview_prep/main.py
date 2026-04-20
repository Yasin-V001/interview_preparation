"""
Main entry point for the Interview Preparation Agent.

Provides a simple command-line interface for running the interview
preparation pipeline with sample or custom inputs.
"""

import logging
import sys
from pathlib import Path

from .flow import InterviewPrepFlow
from .models import InterviewPrepState
from .settings import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def get_sample_inputs() -> tuple[str, str, str]:
    """Get sample inputs for demonstration purposes.
    
    Returns:
        Tuple of (resume_text, job_description, company_name)
    """
    sample_resume = """
    John Doe
    Senior Software Engineer
    
    Professional Experience:
    - Senior Software Engineer at TechCorp (2020-Present)
      * Led development of microservices architecture serving 1M+ users
      * Improved system performance by 40% through optimization
      * Mentored 5 junior engineers
    
    - Software Engineer at StartupXYZ (2018-2020)
      * Built RESTful APIs and web applications
      * Implemented CI/CD pipelines reducing deployment time by 60%
      * Collaborated with product team to define technical requirements
    
    Education:
    - B.S. Computer Science, State University (2018)
    - GPA: 3.8/4.0
    
    Technical Skills:
    - Programming: Python, JavaScript, Java, Go
    - Cloud: AWS, GCP, Docker, Kubernetes
    - Databases: PostgreSQL, MongoDB, Redis
    - Tools: Git, Jenkins, Terraform
    
    Projects:
    - Open-source contribution to popular Python framework
    - Personal blog about software architecture patterns
    """
    
    sample_jd = """
    Senior Software Engineer - Cloud Platform
    
    We are looking for a Senior Software Engineer to join our Cloud Platform team. 
    You will be responsible for designing, developing, and maintaining scalable 
    cloud-native applications that serve millions of users worldwide.
    
    Responsibilities:
    - Design and implement microservices architecture
    - Lead technical discussions and architectural decisions
    - Mentor junior engineers and conduct code reviews
    - Optimize system performance and reliability
    - Collaborate with cross-functional teams
    
    Requirements:
    - 5+ years of software engineering experience
    - Strong experience with cloud platforms (AWS/GCP)
    - Proficiency in at least one modern programming language
    - Experience with containerization and orchestration
    - Excellent problem-solving and communication skills
    
    Nice to have:
    - Experience with distributed systems
    - Knowledge of DevOps practices
    - Open-source contributions
    
    We offer competitive salary, remote work options, and opportunities for growth.
    """
    
    sample_company = "CloudTech Solutions"
    
    return sample_resume.strip(), sample_jd.strip(), sample_company


def print_summary(summary) -> None:
    """Print the interview preparation summary in a readable format.
    
    Args:
        summary: InterviewSummary object to display
    """
    print("\n" + "="*80)
    print("INTERVIEW PREPARATION SUMMARY")
    print("="*80)
    
    print(f"\nCANDIDATE PROFILE:")
    print(f"- {summary.candidate_profile_summary}")
    
    print(f"\nROLE SUMMARY:")
    print(f"- {summary.role_summary}")
    
    print(f"\nCOMPANY SUMMARY:")
    print(f"- {summary.company_summary}")
    
    if summary.recent_company_trends:
        print(f"\nRECENT COMPANY TRENDS:")
        for trend in summary.recent_company_trends:
            print(f"  - {trend}")
    
    print(f"\nCANDIDATE-ROLE FIT:")
    print(f"- {summary.candidate_role_fit}")
    
    print(f"\nCANDIDATE-COMPANY FIT:")
    print(f"- {summary.candidate_company_fit_context}")
    
    if summary.likely_interview_focus_areas:
        print(f"\nLIKELY INTERVIEW FOCUS AREAS:")
        for area in summary.likely_interview_focus_areas:
            print(f"  - {area}")
    
    if summary.likely_questions:
        print(f"\nLIKELY QUESTIONS:")
        for question in summary.likely_questions:
            print(f"  - {question}")
    
    if summary.suggested_talking_points:
        print(f"\nSUGGESTED TALKING POINTS:")
        for point in summary.suggested_talking_points:
            print(f"  - {point}")
    
    if summary.risks_or_gaps_to_prepare_for:
        print(f"\nRISKS/GAPS TO PREPARE FOR:")
        for risk in summary.risks_or_gaps_to_prepare_for:
            print(f"  - {risk}")
    
    print(f"\nFINAL PROMPT SUMMARY:")
    print(f"- {summary.final_prompt_summary}")
    
    print("\n" + "="*80)


def main() -> None:
    """Main entry point for the interview preparation agent."""
    try:
        logger.info("Starting Interview Preparation Agent")
        
        # Get inputs (sample for now, can be replaced with user input)
        resume_text, job_description, company_name = get_sample_inputs()
        
        logger.info(f"Processing interview preparation for {company_name}")
        
        # Initialize the flow with inputs
        initial_state = InterviewPrepState(
            resume_text=resume_text,
            job_description=job_description,
            company_name=company_name
        )
        
        flow = InterviewPrepFlow(initial_state)
        
        # Execute the flow
        logger.info("Executing interview preparation pipeline")
        result = flow.kickoff()
        
        # Get the final summary
        final_summary = flow.get_final_summary()
        
        if final_summary:
            print_summary(final_summary)
            logger.info("Interview preparation completed successfully")
        else:
            logger.error("Failed to generate interview summary")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"Error in main execution: {e}")
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
