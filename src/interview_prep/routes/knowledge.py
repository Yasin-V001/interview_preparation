"""
FastAPI router for knowledge/RAG endpoints.

Provides endpoints for PDF ingestion, Wikipedia ingestion, and knowledge base queries.
"""

import logging
from typing import List

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from ..rag.service import RAGService
from ..schemas.knowledge import (
    WikipediaIngestRequest,
    WikipediaIngestResponse,
    PDFIngestResponse,
    KnowledgeQueryRequest,
    KnowledgeQueryResponse,
)
from ..settings import settings

logger = logging.getLogger(__name__)

# Initialize router
knowledge_router = APIRouter()

# Initialize RAG service (lazy initialization)
_rag_service: RAGService = None


def get_rag_service() -> RAGService:
    """Get or create RAG service instance."""
    global _rag_service
    if _rag_service is None:
        # Use OpenRouter API key for OpenAI embeddings
        _rag_service = RAGService(api_key=settings.openrouter_api_key)
    return _rag_service


@knowledge_router.post("/ingest/pdf", response_model=PDFIngestResponse)
async def ingest_pdf(
    files: List[UploadFile] = File(..., description="PDF files to ingest"),
    session_id: str = Form(..., description="Session identifier"),
    company_name: str = Form(None, description="Optional company name")
):
    """Upload and ingest PDF files into the knowledge base.
    
    Accepts one or more PDF files and ingests them into a session/company knowledge base.
    Files are saved to backend/storage/uploads/{session_id}/ and indexed for retrieval.
    """
    try:
        logger.info(f"PDF ingestion request for session {session_id} with {len(files)} files")
        
        # Validate files
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        # Validate session_id
        if not session_id or not session_id.strip():
            raise HTTPException(status_code=400, detail="session_id is required")
        
        # Get RAG service
        rag_service = get_rag_service()
        
        # Ingest PDFs
        result = rag_service.ingest_pdfs(session_id, files, company_name)
        
        logger.info(f"PDF ingestion completed: {result}")
        return PDFIngestResponse(**result)
        
    except ValueError as e:
        logger.error(f"Validation error in PDF ingestion: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in PDF ingestion: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@knowledge_router.post("/ingest/wiki", response_model=WikipediaIngestResponse)
async def ingest_wikipedia(request: WikipediaIngestRequest):
    """Ingest Wikipedia pages into the knowledge base.
    
    Loads Wikipedia pages by title and adds them to the session/company knowledge base.
    Uses LlamaIndex WikipediaReader for reliable page loading.
    """
    try:
        logger.info(f"Wikipedia ingestion request for session {request.session_id}")
        
        # Validate request
        if not request.pages:
            raise HTTPException(status_code=400, detail="At least one page title is required")
        
        # Get RAG service
        rag_service = get_rag_service()
        
        # Ingest Wikipedia pages
        result = rag_service.ingest_wikipedia(
            request.session_id,
            request.pages,
            request.company_name
        )
        
        logger.info(f"Wikipedia ingestion completed: {result}")
        return WikipediaIngestResponse(**result)
        
    except ValueError as e:
        logger.error(f"Validation error in Wikipedia ingestion: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in Wikipedia ingestion: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@knowledge_router.post("/query", response_model=KnowledgeQueryResponse)
async def query_knowledge_base(request: KnowledgeQueryRequest):
    """Query the stored knowledge base.
    
    Retrieves relevant context and generates an answer using the indexed documents.
    Returns both the generated answer and source documents with relevance scores.
    """
    try:
        logger.info(f"Knowledge base query for session {request.session_id}")
        
        # Validate request
        if not request.query or not request.query.strip():
            raise HTTPException(status_code=400, detail="Query is required")
        
        # Get RAG service
        rag_service = get_rag_service()
        
        # Query knowledge base
        result = rag_service.query_knowledge_base(
            request.session_id,
            request.query,
            request.top_k
        )
        
        # Format sources
        sources = [
            {
                "text": source["text"],
                "source": source["source"],
                "score": source["score"]
            }
            for source in result.get("sources", [])
        ]
        
        logger.info(f"Query completed with {len(sources)} sources")
        return KnowledgeQueryResponse(
            answer=result.get("answer", ""),
            sources=sources
        )
        
    except Exception as e:
        logger.error(f"Error querying knowledge base: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
