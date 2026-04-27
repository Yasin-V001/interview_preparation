"""
Interview Preparation Agent Package.

A production-quality interview preparation system built with CrewAI Flow.
"""

__version__ = "0.1.0"
__author__ = "Interview Prep Team"

from .flow import InterviewPrepFlow
from .schemas.interveiw import InterviewPrepState, ResumeSummary, JDSummary, CompanySummary, InterviewSummary

__all__ = [
    "InterviewPrepFlow",
    "InterviewPrepState", 
    "ResumeSummary",
    "JDSummary",
    "CompanySummary",
    "InterviewSummary"
]
