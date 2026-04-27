"""
Document loaders for RAG system.

Supports loading PDF files and Wikipedia pages using LlamaIndex readers.
"""

import logging
from pathlib import Path
from typing import List

from llama_index.core import Document
from llama_index.core.readers import SimpleDirectoryReader
from llama_index.readers.wikipedia import WikipediaReader

from .config import RAGConfig

logger = logging.getLogger(__name__)


def load_pdf_documents(session_id: str) -> List[Document]:
    """Load PDF documents from a session's upload directory.
    
    Args:
        session_id: The session identifier
        
    Returns:
        List of LlamaIndex Document objects
        
    Raises:
        FileNotFoundError: If no PDFs found in the session directory
        Exception: If PDF loading fails
    """
    upload_dir = RAGConfig.get_upload_dir(session_id)
    
    if not upload_dir.exists():
        logger.warning(f"Upload directory does not exist: {upload_dir}")
        return []
    
    # Find all PDF files in the directory
    pdf_files = list(upload_dir.glob("*.pdf"))
    
    if not pdf_files:
        logger.warning(f"No PDF files found in {upload_dir}")
        return []
    
    logger.info(f"Loading {len(pdf_files)} PDF files from {upload_dir}")
    
    try:
        # Use SimpleDirectoryReader to load PDFs
        reader = SimpleDirectoryReader(input_dir=str(upload_dir), required_exts=[".pdf"])
        documents = reader.load_data()
        
        logger.info(f"Successfully loaded {len(documents)} document chunks from PDFs")
        return documents
        
    except Exception as e:
        logger.error(f"Error loading PDF documents: {e}")
        raise


def load_wikipedia_documents(pages: List[str]) -> List[Document]:
    """Load Wikipedia pages as documents.
    
    Args:
        pages: List of Wikipedia page titles to load
        
    Returns:
        List of LlamaIndex Document objects
        
    Raises:
        Exception: If Wikipedia loading fails
    """
    if not pages:
        logger.warning("No Wikipedia pages specified")
        return []
    
    logger.info(f"Loading {len(pages)} Wikipedia pages: {pages}")
    
    try:
        # Use WikipediaReader to load pages
        reader = WikipediaReader()
        documents = reader.load_data(pages)
        
        logger.info(f"Successfully loaded {len(documents)} Wikipedia documents")
        return documents
        
    except Exception as e:
        logger.error(f"Error loading Wikipedia documents: {e}")
        raise
