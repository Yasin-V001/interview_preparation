"""
Index management for RAG system using ChromaDB.

Handles creation, loading, and persistence of vector indices with ChromaDB.
"""

import logging
from typing import List, Optional

from llama_index.core import Document, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI

from .config import RAGConfig
from .vector_store import ChromaVectorStoreManager

logger = logging.getLogger(__name__)


class IndexManager:
    """Manages vector index creation and persistence using ChromaDB."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize IndexManager.
        
        Args:
            api_key: Optional OpenRouter API key. If None, uses environment variable.
        """
        self.api_key = api_key
        self._embedding_model = None
        self._llm = None
        self._vector_store_manager = None
    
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
    
    @property
    def vector_store_manager(self):
        """Lazy initialization of ChromaDB vector store manager."""
        if self._vector_store_manager is None:
            self._vector_store_manager = ChromaVectorStoreManager(api_key=self.api_key)
        return self._vector_store_manager
    
    def insert_nodes(
        self,
        nodes: List,
        replace_existing: bool = False
    ) -> None:
        """Insert nodes into the ChromaDB vector store.
        
        Args:
            nodes: List of nodes to insert
            replace_existing: If True, delete existing nodes with same source_id before inserting
        """
        # Check for duplicates and optionally replace
        if replace_existing:
            for node in nodes:
                source_id = node.metadata.get("source_id")
                if source_id:
                    self.vector_store_manager.delete_source(source_id)
        
        # Insert nodes into the index
        index = self.vector_store_manager.index
        index.insert_nodes(nodes)
        logger.info(f"Inserted {len(nodes)} nodes into ChromaDB")
    
    def create_or_update_index(
        self,
        session_id: str,
        documents: List[Document],
        company_name: Optional[str] = None,
        source_type: str = "unknown",
        source_name: str = "",
        replace_existing: bool = False
    ) -> int:
        """Create or update a vector index for a session using ChromaDB.
        
        Args:
            session_id: The session identifier
            documents: List of documents to index
            company_name: Optional company name for metadata
            source_type: Type of source (pdf, wiki, etc.)
            source_name: Name of the source (filename, page name, etc.)
            replace_existing: If True, replace existing documents with same source_id
            
        Returns:
            Number of nodes inserted
            
        Raises:
            Exception: If index creation fails
        """
        if not documents:
            logger.warning(f"No documents provided for session {session_id}")
            raise ValueError("Cannot create index with empty document list")
        
        logger.info(f"Creating/updating index for session {session_id} with {len(documents)} documents")
        
        try:
            # Create node parser
            node_parser = SentenceSplitter(
                chunk_size=RAGConfig.CHUNK_SIZE,
                chunk_overlap=RAGConfig.CHUNK_OVERLAP,
            )
            
            # Split documents into nodes with metadata
            nodes = []
            for doc in documents:
                doc_nodes = node_parser.get_nodes_from_documents([doc])
                for node in doc_nodes:
                    # Ensure metadata exists
                    if not node.metadata:
                        node.metadata = {}
                    
                    # Add required metadata
                    node.metadata["session_id"] = session_id
                    node.metadata["company_name"] = company_name or ""
                    node.metadata["source_type"] = source_type
                    node.metadata["source_name"] = source_name
                    
                    # Generate source_id for deduplication
                    if source_type == "pdf":
                        source_id = f"pdf:{session_id}:{source_name}"
                    elif source_type == "wiki":
                        source_id = f"wiki:{session_id}:{source_name}"
                    else:
                        source_id = f"{source_type}:{session_id}:{source_name}"
                    node.metadata["source_id"] = source_id
                    
                    nodes.append(node)
            
            # Insert nodes into ChromaDB
            self.insert_nodes(nodes, replace_existing=replace_existing)
            
            logger.info(f"Successfully inserted {len(nodes)} nodes for session {session_id}")
            return len(nodes)
            
        except Exception as e:
            logger.error(f"Error creating index for session {session_id}: {e}")
            raise
    
    def get_index(self) -> VectorStoreIndex:
        """Get the shared VectorStoreIndex from ChromaDB.
        
        Returns:
            VectorStoreIndex instance
        """
        return self.vector_store_manager.index
