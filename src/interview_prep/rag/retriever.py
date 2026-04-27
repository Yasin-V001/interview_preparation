"""
Retriever for RAG system using ChromaDB.

Handles context retrieval from ChromaDB with metadata filtering by session_id.
"""

import logging
from typing import List, Optional, Dict, Any

from llama_index.core import VectorStoreIndex
from llama_index.core.schema import NodeWithScore
from llama_index.core.vector_stores import MetadataFilters, ExactMatchFilter

from .config import RAGConfig
from .index_manager import IndexManager

logger = logging.getLogger(__name__)


class Retriever:
    """Retrieves relevant context from ChromaDB knowledge base."""
    
    def __init__(self, index_manager: IndexManager):
        """Initialize Retriever.
        
        Args:
            index_manager: IndexManager instance for accessing ChromaDB index
        """
        self.index_manager = index_manager
    
    def retrieve_context(
        self,
        session_id: str,
        query: str,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant context for a query with session filtering.
        
        Args:
            session_id: The session identifier for metadata filtering
            query: The query string
            top_k: Number of top results to return (defaults to config)
            
        Returns:
            List of dictionaries with text, source, and score
            
        Raises:
            Exception: If retrieval fails
        """
        if top_k is None:
            top_k = RAGConfig.DEFAULT_TOP_K
        
        logger.info(f"Retrieving context for session {session_id} with query: {query}")
        
        # Get shared ChromaDB index
        index = self.index_manager.get_index()
        
        try:
            # Create retriever with metadata filter for session_id
            retriever = index.as_retriever(
                similarity_top_k=top_k,
                filters=MetadataFilters(
                    filters=[
                        ExactMatchFilter(
                            key="session_id",
                            value=session_id
                        )
                    ]
                )
            )
            
            # Retrieve nodes
            nodes = retriever.retrieve(query)
            
            # Format results
            results = []
            for node in nodes:
                metadata = node.node.metadata or {}
                source_type = metadata.get("source_type", "unknown")
                source_name = metadata.get("source_name", "unknown")
                source = f"{source_type}:{source_name}"
                
                results.append({
                    "text": node.node.text,
                    "source": source,
                    "score": node.score if hasattr(node, "score") else 0.0,
                    "metadata": metadata,
                })
            
            logger.info(f"Retrieved {len(results)} context chunks for session {session_id}")
            return results
            
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            raise
    
    def query_knowledge_base(
        self,
        session_id: str,
        query: str,
        top_k: Optional[int] = None
    ) -> Dict[str, Any]:
        """Query the knowledge base with session filtering and generate an answer.
        
        Args:
            session_id: The session identifier for metadata filtering
            query: The query string
            top_k: Number of top results to retrieve (defaults to config)
            
        Returns:
            Dictionary with answer and sources
            
        Raises:
            Exception: If query fails
        """
        if top_k is None:
            top_k = RAGConfig.DEFAULT_TOP_K
        
        logger.info(f"Querying knowledge base for session {session_id}")
        
        # Get shared ChromaDB index
        index = self.index_manager.get_index()
        
        try:
            # Create query engine with metadata filter for session_id
            query_engine = index.as_query_engine(
                similarity_top_k=top_k,
                llm=self.index_manager.llm,
                filters=MetadataFilters(
                    filters=[
                        ExactMatchFilter(
                            key="session_id",
                            value=session_id
                        )
                    ]
                )
            )
            
            # Execute query
            response = query_engine.query(query)
            logger.info(f"Query response: {response}")
            
            # Format sources - extract from response metadata
            sources = []
            if hasattr(response, "source_nodes") and response.source_nodes:
                for node in response.source_nodes:
                    # Handle both NodeWithScore and Node types
                    node_obj = node.node if hasattr(node, "node") else node
                    metadata = node_obj.metadata or {}
                    source_type = metadata.get("source_type", "unknown")
                    source_name = metadata.get("source_name", "unknown")
                    source = f"{source_type}:{source_name}"
                    
                    sources.append({
                        "text": node_obj.get_content() if hasattr(node_obj, "get_content") else node_obj.text,
                        "source": source,
                        "score": node.score if hasattr(node, "score") else 0.0,
                    })
            
            logger.info(f"Query completed with {len(sources)} sources for session {session_id}")
            
            return {
                "answer": str(response),
                "sources": sources
            }
            
        except Exception as e:
            logger.error(f"Error querying knowledge base: {e}")
            raise
