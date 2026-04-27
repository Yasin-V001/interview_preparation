"""
RAG module for interview preparation knowledge base.

Provides document ingestion, indexing, and retrieval using LlamaIndex.
"""

from .config import RAGConfig
from .loaders import load_pdf_documents, load_wikipedia_documents
from .index_manager import IndexManager
from .retriever import Retriever
from .service import RAGService

__all__ = [
    "RAGConfig",
    "load_pdf_documents",
    "load_wikipedia_documents",
    "IndexManager",
    "Retriever",
    "RAGService",
]
