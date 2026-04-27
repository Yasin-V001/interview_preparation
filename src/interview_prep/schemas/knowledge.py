"""
Pydantic schemas for knowledge/RAG endpoints.

Defines request and response models for document ingestion and retrieval.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class WikipediaIngestRequest(BaseModel):
    """Request model for Wikipedia page ingestion."""
    
    session_id: str = Field(..., description="Session identifier for the knowledge base")
    pages: List[str] = Field(..., description="List of Wikipedia page titles to ingest")
    company_name: Optional[str] = Field(None, description="Optional company name for metadata")


class WikipediaIngestResponse(BaseModel):
    """Response model for Wikipedia page ingestion."""
    
    status: str = Field(..., description="Status of the ingestion (success/error)")
    session_id: str = Field(..., description="Session identifier")
    pages_ingested: int = Field(..., description="Number of pages successfully ingested")


class PDFIngestResponse(BaseModel):
    """Response model for PDF file ingestion."""
    
    status: str = Field(..., description="Status of the ingestion (success/error)")
    session_id: str = Field(..., description="Session identifier")
    documents_ingested: int = Field(..., description="Number of documents ingested")
    index_path: str = Field(..., description="Path to the persisted index")


class KnowledgeQueryRequest(BaseModel):
    """Request model for querying the knowledge base."""
    
    session_id: str = Field(..., description="Session identifier")
    query: str = Field(..., description="Query string")
    top_k: Optional[int] = Field(5, description="Number of top results to return")


class KnowledgeSource(BaseModel):
    """Model for a single knowledge source."""
    
    text: str = Field(..., description="Retrieved text chunk")
    source: str = Field(..., description="Source document or file name")
    score: float = Field(..., description="Relevance score")


class KnowledgeQueryResponse(BaseModel):
    """Response model for knowledge base query."""
    
    answer: str = Field(..., description="Generated answer to the query")
    sources: List[KnowledgeSource] = Field(..., description="List of source documents with scores")
