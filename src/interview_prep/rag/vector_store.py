"""
ChromaDB vector store integration for RAG system.

Manages ChromaDB client, collection, and vector store for persistent storage.
"""

import logging
from typing import Optional

import chromadb
from llama_index.core import StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

from .config import RAGConfig

logger = logging.getLogger(__name__)


class ChromaVectorStoreManager:
    """Manages ChromaDB vector store for persistent RAG storage."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize ChromaDB vector store manager.
        
        Args:
            api_key: Optional OpenRouter API key for embeddings
        """
        self.api_key = api_key
        self._chroma_client = None
        self._collection = None
        self._vector_store = None
        self._storage_context = None
        self._index = None
        self._embedding_model = None
    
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
            logger.info(f"Embedding model initialized with OpenRouter: {RAGConfig.EMBEDDING_MODEL}")
        return self._embedding_model
        
    @property
    def chroma_client(self):
        """Lazy initialization of ChromaDB client."""
        if self._chroma_client is None:
            self._chroma_client = chromadb.PersistentClient(path=str(RAGConfig.CHROMA_DIR))
            logger.info(f"ChromaDB client initialized at {RAGConfig.CHROMA_DIR}")
        return self._chroma_client
    
    @property
    def collection(self):
        """Get or create ChromaDB collection."""
        if self._collection is None:
            self._collection = self.chroma_client.get_or_create_collection(
                name=RAGConfig.CHROMA_COLLECTION_NAME
            )
            logger.info(f"ChromaDB collection '{RAGConfig.CHROMA_COLLECTION_NAME}' ready")
        return self._collection
    
    @property
    def vector_store(self):
        """Get ChromaVectorStore instance."""
        if self._vector_store is None:
            self._vector_store = ChromaVectorStore(chroma_collection=self.collection)
            logger.info("ChromaVectorStore initialized")
        return self._vector_store
    
    @property
    def storage_context(self):
        """Get storage context with Chroma vector store."""
        if self._storage_context is None:
            self._storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
            logger.info("Storage context with Chroma vector store created")
        return self._storage_context
    
    @property
    def index(self):
        """Get or create VectorStoreIndex with OpenRouter embedding model."""
        if self._index is None:
            self._index = VectorStoreIndex.from_vector_store(
                vector_store=self.vector_store,
                storage_context=self.storage_context,
                embed_model=self.embedding_model
            )
            logger.info("VectorStoreIndex created from Chroma vector store with OpenRouter embeddings")
        return self._index
    
    def check_source_exists(self, source_id: str) -> bool:
        """Check if a source_id already exists in the collection.
        
        Args:
            source_id: The unique source identifier (e.g., "pdf:session:filename")
            
        Returns:
            True if source exists, False otherwise
        """
        try:
            # Query collection for documents with matching source_id
            results = self.collection.get(
                where={"source_id": source_id},
                limit=1
            )
            return len(results.get("ids", [])) > 0
        except Exception as e:
            logger.error(f"Error checking source existence: {e}")
            return False
    
    def delete_source(self, source_id: str) -> bool:
        """Delete all documents with the given source_id.
        
        Args:
            source_id: The unique source identifier to delete
            
        Returns:
            True if deletion succeeded, False otherwise
        """
        try:
            # Get all document IDs with matching source_id
            results = self.collection.get(where={"source_id": source_id})
            doc_ids = results.get("ids", [])
            
            if doc_ids:
                self.collection.delete(ids=doc_ids)
                logger.info(f"Deleted {len(doc_ids)} documents with source_id: {source_id}")
                return True
            
            return False
        except Exception as e:
            logger.error(f"Error deleting source {source_id}: {e}")
            return False
    
    def get_collection_stats(self) -> dict:
        """Get statistics about the collection.
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            count = self.collection.count()
            return {
                "collection_name": RAGConfig.CHROMA_COLLECTION_NAME,
                "total_documents": count
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {
                "collection_name": RAGConfig.CHROMA_COLLECTION_NAME,
                "total_documents": 0,
                "error": str(e)
            }
