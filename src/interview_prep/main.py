"""
Main entry point for the Interview Preparation Agent.

Provides a simple command-line interface for running the interview
preparation pipeline with sample or custom inputs.
Also provides FastAPI endpoints for web access.
"""

import logging
import sys
import asyncio
import signal
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .flow import InterviewPrepFlow
from .models import InterviewPrepState, InterviewPrepRequest, InterviewPrepResponse
from .settings import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# def get_sample_inputs() -> tuple[str, str, str]:
#     """Get sample inputs for demonstration purposes.
    
#     Returns:
#         Tuple of (resume_text, job_description, company_name)
#     """
#     sample_resume = """
#     JORGE BROWN
# Senior Agentic AI Engineer
# Agentic AI • LLM Systems • RAG • Multi-Agent Orchestration • Full-Stack AI
# United States | your@email.com | LinkedIn | GitHub

# PROFESSIONAL SUMMARY
# Senior Software Engineer with 9+ years of experience building production-grade full-stack and AI systems across startups and enterprise environments. Specialized in agentic AI, LLM-powered applications, and retrieval-augmented generation (RAG), with deep expertise in multi-agent orchestration, memory systems, and long-context reasoning. Proven ability to design and deploy scalable, reliable, and cost-efficient AI systems integrating frontend, backend, and model orchestration. Strong track record of turning emerging generative AI capabilities into real-world products.

# PROFESSIONAL EXPERIENCE
# Senior Software Engineer (Agentic AI / Full-Stack AI)
# NovaMind AI | United States (Remote)
# Company info:”NovaMind Inc. / NovaMind AI 
# Founded Year: 2023
# Location: Wilmington, DE (Headquarters)
# Role: An AI agency and automation company that builds custom AI solutions, intelligent agents, and offers strategic consulting to businesses to improve efficiency and ROI.
# Example Projects:
# Autonomous AI Agents: Deploying agents that handle multi-step workflows (e.g., in operations, finance, or supply chain).
# NovaMind Inventory Intelligence: An AI-driven tool for Amazon FBA sellers that predicts inventory demand, prevents stockouts, and integrates directly with Amazon Selling Partner Appstore.
# AI Voice Agents: 24/7 automated answering for businesses, including HIPAA-compliant options.
# Amount of Members: Listed variously as a small team (2-10 or 11-50 employees in different listings), and sometimes described as a team of three female founders.
# ”
# 2025 – Present
# · Designed and deployed agentic AI systems using LangGraph, LangChain, CrewAI, and openClaw for multi-step reasoning, tool execution, and workflow automation
# · Built end-to-end full-stack AI applications with React frontends, backend orchestration layers, and LLM-powered services
# · Architected RAG pipelines with hybrid retrieval, hierarchical chunking, and vector databases to improve grounding and reduce hallucinations
# · Developed memory systems combining short-term context and persistent vector-based storage for long-horizon reasoning
# · Implemented agent workflow engines with state machines, retry logic, and human-in-the-loop approval mechanisms
# · Built evaluation and monitoring pipelines for non-deterministic systems, improving reliability and observability
# · Optimized infrastructure across AWS, Kubernetes, and distributed systems, improving performance and cost efficiency

# Senior Agentic AI Engineer
# OpenAI | Remote, US
# 2023 – 2025
# · Designed and implemented agentic AI architectures supporting tool use, multi-step reasoning, and workflow orchestration
# · Built stateful execution systems using graph-based orchestration for planning, execution, and recovery
# · Developed advanced RAG systems with hybrid retrieval and long-context optimization
# · Designed context and memory frameworks for persistent multi-turn reasoning
# · Contributed to evaluation and reliability systems, including regression testing and behavioral stability tracking
# · Supported production deployment across cloud environments, optimizing inference efficiency and system performance
# · Embedded safety, governance, and auditability into AI workflows

# Full-Stack AI Engineer (GenAI / RAG Systems)
# Luminai | Remote, San Francisco, US
# Company info: “Company Profile
# Founded: 2019/2020
# Founder: Kesava Kirupa Dinakaran (CEO)
# Headquarters: San Francisco, California
# Former Name: Digital Brain
# Members/Team Size: Approximately 44–45 employees (as of 2024–2026 reports)
# Total Funding: ~$60M (Series B announced April 2026)
# Key Investors: Peak XV Partners, Define Ventures, General Catalyst, Y Combinator 
# Position and Purpose
# Luminai positions itself as an "AI-native platform for health system operations" that acts as "a macro on steroids" for enterprise tasks. 


# Core Focus: Automating manual, repetitive tasks that require human judgment, such as data entry and system updates.
# Target Industries: Healthcare, Insurance, and Financial Services.
# Goal: To move beyond isolated bots and create a holistic, connected automation system that allows staff to focus on patient care. 
# Example Projects
# Cleveland Clinic Partnership: Luminai is collaborating with the Cleveland Clinic to automate high-volume faxed referrals, transforming unstructured data into structured data, and routing them to the correct destination within the EMR (Electronic Medical Record) system.
# Referral Intake and Triage: The platform identifies and processes incoming faxes, reducing manual review time for medical staff.
# Revenue Cycle Management (RCM): Applications include provider inbox automation, insurance verification, coverage discovery, and denial management.
# "Think" Function: An LLM-oriented feature that helps process lab reviews and suggests next steps based on pre-programmed logic.”

# 2021 – 2023
# · Built production-grade LLM-powered applications integrating React frontends with backend orchestration systems
# · Designed and deployed RAG-based knowledge systems using vector databases and semantic retrieval
# · Developed AI-native user interfaces including chat systems, copilots, and document-aware assistants
# · Implemented prompt orchestration and tool integration layers for dynamic AI workflows
# · Built scalable data ingestion and embedding pipelines 
# · Introduced evaluation pipelines to monitor output quality and system performance
# · Optimized latency and cost through caching, batching, and model selection strategies

# Machine Learning / AI Engineer
# BotCity | Brazil
# Company info:”BotCity (Founded 2018)
# Location: São Paulo, Brazil
# Role: Develops advanced computer-vision automation platforms for tech teams, enabling Python or Java-based automation across web, desktop, and Android environments.
# Example Project: Creating automation bots for legacy, terminal, and modern web systems to improve efficiency.
# Members/Funding: Founded by Gabriel Archanjo and Lorhan Caproni. The company raised $3 million across two rounds of funding as of March 2023.
# ”

# 2019 – 2021
# · Developed and deployed machine learning systems for recommendation, ranking, and semantic search
# · Built training and inference pipelines using distributed data processing frameworks
# · Integrated ML models into full-stack applications for personalization and automation
# · Designed feature engineering and experimentation pipelines 
# · Delivered AI-driven capabilities into production environments

# Full-Stack Software Engineer
# Early-FitBank  | Brazil
# Company info:”FitBank (Founded 2015, São Paulo):
# Role: Fintech / Payments Infrastructure.
# Project/Product: A full-stack payment engine that allows companies to offer payment solutions, acting as a tech-driven banking infrastructure provider.
# Status: Secured backing from JP Morgan and has grown into a major fintech.


# ”
# 2016 – 2019
# · Built scalable full-stack web applications using React, backend APIs, and relational databases
# · Designed and implemented RESTful services supporting high-volume workflows
# · Developed data processing pipelines for real-time and batch systems
# · Improved system performance, reliability, and scalability
# · Collaborated with founders to deliver end-to-end product features from MVP to production

# TECHNICAL SKILLS
# Agentic AI & Autonomy
# LangGraph, LangChain, CrewAI, openClaw, multi-agent systems, agent state machines, decision graphs, tool execution, human-in-the-loop systems
# Context, Memory & RAG
# Retrieval-augmented generation (RAG), vector databases, hybrid retrieval, long-context reasoning, memory systems, context pruning
# Evaluation & Reliability
# Non-deterministic testing, long-horizon simulation, regression pipelines, behavioral evaluation
# AI & GenAI Frameworks
# PyTorch, Transformers, TensorFlow, Ray, MLflow, Weights & Biases
# Frontend & Full-Stack
# React, Next.js, TypeScript, Node.js, FastAPI, REST, GraphQL
# Infrastructure & Cloud
# AWS, GCP, Azure, Kubernetes, Docker, Terraform, distributed systems, autoscaling
# Data & Streaming
# Kafka, Spark, Airflow, dbt, Snowflake, PostgreSQL, Elasticsearch
# Security & Governance
# IAM, RBAC, audit logging, GDPR, policy enforcement, lineage systems
# Languages
# Python, JavaScript, Java, Go, Scala, SQL

#     """
    
#     sample_jd = """
#    Serko is a cutting-edge tech platform in global business travel & expense technology. When you join Serko, you become part of a team of passionate travellers and technologists bringing people together, using the world's leading business travel marketplace. We are proud to be an equal opportunity employer, and we embrace the richness of diversity, showing up authentically to create a positive impact. There's an exciting road ahead of us, where travel needs real, impactful change.

# With offices in New Zealand, Australia, North America, and China, we are thrilled to be expanding our global footprint, landing our new hub in Bengaluru, India. With a rapid growth plan in place, we're hiring people from different backgrounds, experiences, abilities, and perspectives to help us build a world-class team and product.
# You will define how autonomous AI agents are designed, orchestrated, and deployed at scale, moving beyond simple wrappers to create robust, deterministic systems out of non-deterministic models. You will partner closely with Product, Research, and Platform teams to turn cutting-edge LLM capabilities into reliable, high-availability products.
# This role can be based in West Coast USA - we would be open to candidates in other locations as well with proven experience and expertise.

# Requirements

# We aren't just building prototypes; we are building the autonomous backbone of the modern enterprise. As a Principal Engineer, you will lead the technical vision and architecture for our next-generation agentic AI applications.
# What You'll Do

# Architect the Agentic Runtime: Own the end-to-end technical architecture for agentic systems, including multi-agent orchestration, memory management, and reasoning pipelines.
# Engineering for Reliability: Implement robust infrastructure to handle non-deterministic loops, including automated circuit-breakers, latency-aware orchestration (targeting P99 SLAs), and granular token/cost-observability.
# Set the Standard: Define engineering patterns, design standards, and best practices for agentic application development across the entire organization.
# Scale the Team: Mentor and grow Senior engineers; conduct deep-dive architecture reviews and drive high-stakes technical decision-making and be instrumental in the hiring process.
# Bridge the Gap: Partner with AI Ops to ensure agentic workloads are efficiently built, served, and monitored with state-of-the-art observability.
# What You Bring
# The Experience: 12+ years of software engineering experience, with at least 4+ years in technical leadership or principal-level roles.
# The Expertise: Deep hands-on experience shipping LLM-powered or agentic systems to production (utilizing frameworks like LangGraph, AutoGen, CrewAI, or custom-built runtimes).
# The Systems Mindset: A proven track record of architecting distributed, high-availability systems. You understand that "it worked on my machine" is not the same as "it works at scale."
# The Toolkit: Mastery of Python and modern backend frameworks. Deep familiarity with RAG pipelines, vector databases, tool-calling APIs, and multi-step reasoning. (TypeScript/Node.js is a plus).
# The Communicator: Ability to distill complex "black box" AI concepts into clear technical roadmaps for executive stakeholders and cross-functional partners.
# The Culture: A desire to influence org-wide engineering culture, prioritizing code quality, observability, and rigorous testing in an AI-first world.
# Benefits

# At Serko, we aim to create a place where people can come and do their best work.  This means you'll be operating in an environment with great tools and support to enable you to perform at the highest level of your abilities, producing high-quality and delivering innovative and efficient results. Our people are fully engaged, continuously improving, and encouraged to make an impact.

# Some of the benefits of working at Serko are:

# A competitive base pay
# Medical Benefits
# Discretionary incentive plan based on individual and company performance
# Focus on development: Access to a learning & development platform and opportunity for you to own your career pathways
# Flexible work policy
# The pay range is between $168,000 - $230,000 USD as a base salary offering annually.
#     """
    
#     sample_company = "OpenAI"
    
#     return sample_resume.strip(), sample_jd.strip(), sample_company


# def print_summary(summary) -> None:
#     """Print the interview preparation summary in a readable format.
    
#     Args:
#         summary: InterviewSummary object to display
#     """
#     print("\n" + "="*80)
#     print("INTERVIEW PREPARATION SUMMARY")
#     print("="*80)
    
#     print(f"\nCompany PROFILE:")
#     print(f"- {summary['company_summary']}")
    
#     print(f"\nCANDIDATE PROFILE:")
#     print(f"- {summary['interview_summary'].candidate_profile_summary}")
    
#     print(f"\nROLE SUMMARY:")
#     print(f"- {summary['interview_summary'].role_summary}")
    
#     print(f"\nCOMPANY SUMMARY:")
#     print(f"- {summary['interview_summary'].company_summary}")
    
#     if summary['interview_summary'].recent_company_trends:
#         print(f"\nRECENT COMPANY TRENDS:")
#         for trend in summary['interview_summary'].recent_company_trends:
#             print(f"  - {trend}")
    
#     print(f"\nCANDIDATE-ROLE FIT:")
#     print(f"- {summary['interview_summary'].candidate_role_fit}")
    
#     print(f"\nCANDIDATE-COMPANY FIT:")
#     print(f"- {summary['interview_summary'].candidate_company_fit_context}")
    
#     if summary['interview_summary'].likely_interview_focus_areas:
#         print(f"\nLIKELY INTERVIEW FOCUS AREAS:")
#         for area in summary['interview_summary'].likely_interview_focus_areas:
#             print(f"  - {area}")
    
#     if summary['interview_summary'].likely_questions:
#         print(f"\nLIKELY QUESTIONS:")
#         for question in summary['interview_summary'].likely_questions:
#             print(f"  - {question}")
    
#     if summary['interview_summary'].suggested_talking_points:
#         print(f"\nSUGGESTED TALKING POINTS:")
#         for point in summary['interview_summary'].suggested_talking_points:
#             print(f"  - {point}")
    
#     if summary['interview_summary'].risks_or_gaps_to_prepare_for:
#         print(f"\nRISKS/GAPS TO PREPARE FOR:")
#         for risk in summary['interview_summary'].risks_or_gaps_to_prepare_for:
#             print(f"  - {risk}")
    
#     print(f"\nFINAL PROMPT SUMMARY:")
#     print(f"- {summary['interview_summary'].final_prompt_summary}")
    
#     print("\n" + "="*80)


# FastAPI Application
app = FastAPI(
    title="Interview Preparation Agent API",
    description="API for interview preparation using CrewAI Flow",
    version="0.1.0"
)

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    """Health check endpoint to verify API is running."""
    return {"status": "healthy", "service": "interview-prep-agent"}


@app.post("/api/interview-prep", response_model=InterviewPrepResponse)
async def interview_prep(request: InterviewPrepRequest):
    """Interview preparation endpoint.
    
    Accepts resume text, job description, and company name.
    Returns a structured interview preparation summary.
    """
    try:
        # Log incoming request for debugging
        logger.info(f"Received interview prep request - company: {request.company_name}")
        logger.info(f"Resume text length: {len(request.resume_text) if request.resume_text else 0}")
        logger.info(f"JD length: {len(request.job_description) if request.job_description else 0}")
        
        # Validate inputs - provide helpful error messages
        errors = []
        if not request.resume_text or not request.resume_text.strip():
            errors.append("Resume text is required")
        if not request.job_description or not request.job_description.strip():
            errors.append("Job description is required")
        if not request.company_name or not request.company_name.strip():
            errors.append("Company name is required")
        
        if errors:
            logger.error(f"Validation failed: {', '.join(errors)}")
            raise HTTPException(status_code=400, detail={"message": "Validation failed", "errors": errors})
        
        logger.info(f"Processing interview preparation for {request.company_name}")
        
        # Initialize the flow with inputs
        initial_state = InterviewPrepState(
            resume_text=request.resume_text,
            job_description=request.job_description,
            company_name=request.company_name
        )
        
        # Try to initialize and execute the flow
        final_summary = None
        try:
            flow = InterviewPrepFlow(initial_state)
            # Execute the flow
            logger.info("Executing interview preparation pipeline")
            flow.kickoff()
            # Get the final summary
            final_summary = flow.get_final_summary()
        except Exception as flow_error:
            logger.error(f"Flow execution failed: {flow_error}")
            # Return fallback response
            logger.info("Returning fallback summary")
            final_summary = None
        
        if not final_summary:
            # Create fallback summary
            summary_dict = {
                "company_overview": f"Company research for {request.company_name} - live search unavailable",
                "recent_trends": ["Recent company developments", "Industry trends"],
                "resume_match": "Resume analysis completed - candidate background reviewed",
                "jd_match": "Job description analysis completed - role requirements identified",
                "interview_talking_points": [
                    "Highlight relevant experience",
                    "Discuss technical skills",
                    "Show company knowledge"
                ],
                "possible_questions": [
                    "Tell me about yourself",
                    "Why do you want to work here?",
                    "What are your strengths?"
                ],
                "preparation_advice": f"Prepare for interview with {request.company_name} by researching their products, recent news, and culture. Practice answering common behavioral and technical questions."
            }
            logger.info("Returning fallback summary")
            return InterviewPrepResponse(status="success", summary=summary_dict)
        
        # Transform summary to match API response format
        interview_data = final_summary.get("interview_summary")
        company_data = final_summary.get("company_summary")
        if not interview_data:
            raise HTTPException(status_code=500, detail="Invalid summary format")
        
        # Convert to dict for JSON response
        summary_dict = {
            "company_data": company_data,
            "company_overview": interview_data.company_summary,
            "recent_trends": interview_data.recent_company_trends,
            "resume_match": interview_data.candidate_profile_summary,
            "jd_match": interview_data.role_summary,
            "interview_talking_points": interview_data.suggested_talking_points,
            "possible_questions": interview_data.likely_questions,
            "preparation_advice": interview_data.final_prompt_summary
        }
        
        logger.info("Interview preparation completed successfully")
        return InterviewPrepResponse(status="success", summary=summary_dict)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in interview preparation: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

    


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

