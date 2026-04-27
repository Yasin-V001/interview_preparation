"""
High-level service for RAG operations.

Provides document ingestion and retrieval services for the interview preparation workflow.
"""

import logging
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any

from fastapi import UploadFile

from .config import RAGConfig
from .loaders import load_pdf_documents, load_wikipedia_documents
from .index_manager import IndexManager
from .retriever import Retriever

logger = logging.getLogger(__name__)


class RAGService:
    """High-level service for RAG operations."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize RAGService.
        
        Args:
            api_key: Optional OpenRouter API key
        """
        self.index_manager = IndexManager(api_key=api_key)
        self.retriever = Retriever(self.index_manager)
        RAGConfig.ensure_storage_dirs()
    
    def ingest_pdfs(
        self,
        session_id: str,
        files: List[UploadFile],
        company_name: Optional[str] = None,
        replace_existing: bool = False
    ) -> Dict[str, Any]:
        """Ingest PDF files into the ChromaDB knowledge base.
        
        Args:
            session_id: The session identifier
            files: List of uploaded PDF files
            company_name: Optional company name for metadata
            replace_existing: If True, replace existing documents with same source_id
            
        Returns:
            Dictionary with ingestion status and details
            
        Raises:
            Exception: If ingestion fails
        """
        logger.info(f"Ingesting {len(files)} PDF files for session {session_id}")
        
        # Validate session_id
        if not session_id or not session_id.strip():
            raise ValueError("session_id is required")
        
        # Save uploaded files
        upload_dir = RAGConfig.get_upload_dir(session_id)
        saved_files = []
        
        for file in files:
            if not file.filename.endswith(".pdf"):
                logger.warning(f"Skipping non-PDF file: {file.filename}")
                continue
            
            file_path = upload_dir / file.filename
            
            try:
                with open(file_path, "wb") as f:
                    shutil.copyfileobj(file.file, f)
                saved_files.append(file_path)
                logger.info(f"Saved file: {file_path}")
            except Exception as e:
                logger.error(f"Error saving file {file.filename}: {e}")
                raise
        
        if not saved_files:
            raise ValueError("No valid PDF files were uploaded")
        
        # Load documents
        documents = load_pdf_documents(session_id)
        
        if not documents:
            raise ValueError("No documents could be loaded from the uploaded PDFs")
        
        # Insert documents into ChromaDB with metadata
        total_nodes = 0
        for file_path in saved_files:
            file_name = file_path.name
            file_docs = [doc for doc in documents if file_name in str(doc.metadata.get("file_name", ""))]
            
            if file_docs:
                nodes_inserted = self.index_manager.create_or_update_index(
                    session_id=session_id,
                    documents=file_docs,
                    company_name=company_name,
                    source_type="pdf",
                    source_name=file_name,
                    replace_existing=replace_existing
                )
                total_nodes += nodes_inserted
        
        return {
            "status": "success",
            "session_id": session_id,
            "documents_ingested": len(documents),
            "nodes_inserted": total_nodes,
        }
    
    def ingest_wikipedia(
        self,
        session_id: str,
        pages: List[str],
        company_name: Optional[str] = None,
        replace_existing: bool = False
    ) -> Dict[str, Any]:
        """Ingest Wikipedia pages into the ChromaDB knowledge base.
        
        Args:
            session_id: The session identifier
            pages: List of Wikipedia page titles
            company_name: Optional company name for metadata
            replace_existing: If True, replace existing documents with same source_id
            
        Returns:
            Dictionary with ingestion status and details
            
        Raises:
            Exception: If ingestion fails
        """
        logger.info(f"Ingesting {len(pages)} Wikipedia pages for session {session_id}")
        
        # Validate session_id
        if not session_id or not session_id.strip():
            raise ValueError("session_id is required")
        
        if not pages:
            raise ValueError("No Wikipedia pages specified")
        
        # Load Wikipedia documents
        documents = load_wikipedia_documents(pages)
        
        if not documents:
            raise ValueError("No documents could be loaded from Wikipedia")
        
        # Insert documents into ChromaDB with metadata
        total_nodes = 0
        for doc in documents:
            page_name = doc.metadata.get("page_name", "unknown")
            nodes_inserted = self.index_manager.create_or_update_index(
                session_id=session_id,
                documents=[doc],
                company_name=company_name,
                source_type="wiki",
                source_name=page_name,
                replace_existing=replace_existing
            )
            total_nodes += nodes_inserted
        
        return {
            "status": "success",
            "session_id": session_id,
            "pages_ingested": len(documents),
            "nodes_inserted": total_nodes,
        }
    
    def query_knowledge_base(
        self,
        session_id: str,
        query: str,
        top_k: int = None
    ) -> Dict[str, Any]:
        """Query the knowledge base.
        
        Args:
            session_id: The session identifier
            query: The query string
            top_k: Number of top results to return
            
        Returns:
            Dictionary with answer and sources
        """
        return self.retriever.query_knowledge_base(session_id, query, top_k)
    
    def get_interview_prep_context(
        self,
        session_id: str,
        resume_text: str,
        jd_text: str,
        company_name: str
    ) -> str:
        """Retrieve context for interview preparation.
        
        Runs multiple queries to gather comprehensive context:
        - Company overview and products
        - Role requirements and interview topics
        - Recent background and industry context
        - Candidate fit based on resume and JD
        
        Args:
            session_id: The session identifier
            resume_text: Resume text for context
            jd_text: Job description for context
            company_name: Company name
            
        Returns:
            Formatted context string for injection into prompts
        """
        logger.info(f"Gathering interview prep context for session {session_id}")
        
        # Define queries for different aspects
        queries = [
            f"company overview, products, customers, business model for {company_name}",
            f"role requirements and likely interview topics based on job description: {jd_text[:500]}",
            f"recent background and industry context for {company_name}",
            f"candidate fit analysis based on resume: {resume_text[:500]} and job description",
        ]
        
        all_context = []
        
        for query in queries:
            try:
                results = self.retriever.retrieve_context(session_id, query, top_k=3)
                if results:
                    context_text = "\n".join([r["text"] for r in results])
                    all_context.append(f"Query: {query}\nContext: {context_text}")
            except Exception as e:
                logger.warning(f"Error retrieving context for query '{query}': {e}")
                continue
        
        if not all_context:
            logger.warning("No context retrieved from knowledge base")
            return ""
        
        # Format context for prompt injection
        formatted_context = "\n\n".join(all_context)
        return formatted_context
