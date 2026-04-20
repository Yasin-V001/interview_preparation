"""
Utility functions for the Interview Preparation Agent.

Provides common helper functions used across the application.
"""

import logging
import re
from typing import Any, Dict

from .settings import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def clean_text(text: str) -> str:
    """Clean and normalize text input.
    
    Removes excessive whitespace, normalizes line breaks, and strips
    leading/trailing whitespace.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned, normalized text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Normalize line breaks
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def validate_input(text: str, field_name: str) -> str:
    """Validate and clean input text.
    
    Args:
        text: Input text to validate
        field_name: Name of the field for error messages
        
    Returns:
        Cleaned text
        
    Raises:
        ValueError: If text is empty after cleaning
    """
    cleaned_text = clean_text(text)
    
    if not cleaned_text:
        raise ValueError(f"{field_name} cannot be empty")
    
    if len(cleaned_text) < 50:
        logger.warning(f"{field_name} is quite short ({len(cleaned_text)} characters)")
    
    return cleaned_text


def pydantic_to_dict(model: Any) -> Dict[str, Any]:
    """Convert Pydantic model to dictionary for logging/debugging.
    
    Args:
        model: Pydantic model instance
        
    Returns:
        Dictionary representation of the model
    """
    if hasattr(model, 'model_dump'):
        return model.model_dump()
    elif hasattr(model, 'dict'):
        return model.dict()
    else:
        return model.__dict__


def safe_get_nested(data: Dict[str, Any], path: str, default: Any = None) -> Any:
    """Safely get nested dictionary values using dot notation.
    
    Args:
        data: Dictionary to search
        path: Dot-separated path (e.g., 'user.profile.name')
        default: Default value if path not found
        
    Returns:
        Value at the path or default
    """
    keys = path.split('.')
    current = data
    
    try:
        for key in keys:
            current = current[key]
        return current
    except (KeyError, TypeError):
        return default


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """Truncate text to specified length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix
