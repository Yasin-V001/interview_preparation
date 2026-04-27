"""
Index management for RAG system.

Handles creation, loading, and persistence of LlamaIndex vector stores.
"""

import logging
from pathlib import Path
from typing import List, Optional

from llama_index.core import Document, VectorStoreIndex, StorageContext, load_index_from_storage
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI

from .config import RAGConfig

logger = logging.getLogger(__name__)


class IndexManager:
    """Manages vector index creation and persistence."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize IndexManager.
        
        Args:
            api_key: Optional OpenRouter API key. If None, uses environment variable.
        """
        self.api_key = api_key
        self._embedding_model = None
        self._llm = None
    
    @property
    def embedding_model(self):
        """Lazy initialization of embedding model using OpenRouter."""
        if self._embedding_model is None:
            self._embedding_model = OpenAIEmbedding(
                model=RAGConfig.EMBEDDING_MODEL,
                api_key=self.api_key,
                embed_batch_size=100,
                api_base=RAGConfig.EMBEDDING_BASE_URL,
            )
        return self._embedding_model
    
    @property
    def llm(self):
        """Lazy initialization of LLM using OpenRouter."""
        if self._llm is None:
            self._llm = OpenAI(
                model=RAGConfig.LLM_MODEL,
                api_key=self.api_key,
                temperature=RAGConfig.LLM_TEMPERATURE,
                api_base=RAGConfig.LLM_BASE_URL,
            )
        return self._llm
    
    def create_or_update_index(
        self,
        session_id: str,
        documents: List[Document],
        company_name: Optional[str] = None
    ) -> VectorStoreIndex:
        """Create or update a vector index for a session.
        
        Args:
            session_id: The session identifier
            documents: List of documents to index
            company_name: Optional company name for metadata
            
        Returns:
            VectorStoreIndex instance
            
        Raises:
            Exception: If index creation fails
        """
        if not documents:
            logger.warning(f"No documents provided for session {session_id}")
            raise ValueError("Cannot create index with empty document list")
        
        logger.info(f"Creating/updating index for session {session_id} with {len(documents)} documents")
        
        try:
            # Add company metadata to documents if provided
            if company_name:
                for doc in documents:
                    if not doc.metadata:
                        doc.metadata = {}
                    doc.metadata["company"] = company_name
                    doc.metadata["session_id"] = session_id
            
            # Create node parser
            node_parser = SentenceSplitter(
                chunk_size=RAGConfig.CHUNK_SIZE,
                chunk_overlap=RAGConfig.CHUNK_OVERLAP,
            )
            
            # Create index
            index = VectorStoreIndex.from_documents(
                documents,
                embed_model=self.embedding_model,
                transformations=[node_parser],
                show_progress=True,
            )
            
            # Persist index
            self.persist_index(session_id, index)
            
            logger.info(f"Index created and persisted for session {session_id}")
            return index
            
        except Exception as e:
            logger.error(f"Error creating index for session {session_id}: {e}")
            raise
    
    def load_index(self, session_id: str) -> Optional[VectorStoreIndex]:
        """Load an existing index for a session.
        
        Args:
            session_id: The session identifier
            
        Returns:
            VectorStoreIndex instance if exists, None otherwise
        """
        index_dir = RAGConfig.get_index_dir(session_id)
        
        if not index_dir.exists():
            logger.info(f"No existing index found for session {session_id}")
            return None
        
        try:
            # Create storage context from persisted directory
            storage_context = StorageContext.from_defaults(persist_dir=str(index_dir))
            
            # Load index from storage
            index = load_index_from_storage(
                storage_context=storage_context,
                embed_model=self.embedding_model,
            )
            
            logger.info(f"Successfully loaded index for session {session_id}")
            return index
            
        except Exception as e:
            logger.error(f"Error loading index for session {session_id}: {e}")
            return None
    
    def persist_index(self, session_id: str, index: VectorStoreIndex) -> None:
        """Persist an index to disk.
        
        Args:
            session_id: The session identifier
            index: The VectorStoreIndex to persist
        """
        index_dir = RAGConfig.get_index_dir(session_id)
        
        try:
            index.storage_context.persist(persist_dir=str(index_dir))
            logger.info(f"Index persisted to {index_dir}")
        except Exception as e:
            logger.error(f"Error persisting index for session {session_id}: {e}")
            raise
