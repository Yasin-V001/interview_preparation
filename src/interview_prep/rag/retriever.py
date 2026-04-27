"""
Retriever for RAG system.

Handles context retrieval from vector indexes with scoring and metadata.
"""

import logging
from typing import List, Optional, Dict, Any

from llama_index.core import VectorStoreIndex
from llama_index.core.schema import NodeWithScore

from .config import RAGConfig
from .index_manager import IndexManager

logger = logging.getLogger(__name__)


class Retriever:
    """Retrieves relevant context from knowledge base."""
    
    def __init__(self, index_manager: IndexManager):
        """Initialize Retriever.
        
        Args:
            index_manager: IndexManager instance for loading indexes
        """
        self.index_manager = index_manager
    
    def retrieve_context(
        self,
        session_id: str,
        query: str,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant context for a query.
        
        Args:
            session_id: The session identifier
            query: The query string
            top_k: Number of top results to return (defaults to config)
            
        Returns:
            List of dictionaries with text, source, and score
            
        Raises:
            Exception: If retrieval fails or index doesn't exist
        """
        if top_k is None:
            top_k = RAGConfig.DEFAULT_TOP_K
        
        logger.info(f"Retrieving context for session {session_id} with query: {query}")
        
        # Load index
        index = self.index_manager.load_index(session_id)
        
        if index is None:
            logger.warning(f"No index found for session {session_id}")
            return []
        
        try:
            # Create retriever
            retriever = index.as_retriever(
                similarity_top_k=top_k,
            )
            
            # Retrieve nodes
            nodes = retriever.retrieve(query)
            
            # Format results
            results = []
            for node in nodes:
                results.append({
                    "text": node.node.text,
                    "source": node.node.metadata.get("file_name", "unknown"),
                    "score": node.score if hasattr(node, "score") else 0.0,
                    "metadata": node.node.metadata,
                })
            
            logger.info(f"Retrieved {len(results)} context chunks")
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
        """Query the knowledge base and generate an answer.
        
        Args:
            session_id: The session identifier
            query: The query string
            top_k: Number of top results to retrieve (defaults to config)
            
        Returns:
            Dictionary with answer and sources
            
        Raises:
            Exception: If query fails or index doesn't exist
        """
        if top_k is None:
            top_k = RAGConfig.DEFAULT_TOP_K
        
        logger.info(f"Querying knowledge base for session {session_id}")
        
        # Load index
        index = self.index_manager.load_index(session_id)
        
        if index is None:
            logger.warning(f"No index found for session {session_id}")
            return {
                "answer": "No knowledge base found for this session. Please ingest documents first.",
                "sources": []
            }
        
        try:
            # Create query engine with source nodes
            query_engine = index.as_query_engine(
                similarity_top_k=top_k,
                llm=self.index_manager.llm,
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
                    sources.append({
                        "text": node_obj.get_content() if hasattr(node_obj, "get_content") else node_obj.text,
                        "source": node_obj.metadata.get("file_name", "unknown") if node_obj.metadata else "unknown",
                        "score": node.score if hasattr(node, "score") else 0.0,
                    })
            
            logger.info(f"Query completed with {len(sources)} sources")
            
            return {
                "answer": str(response),
                "sources": sources
            }
            
        except Exception as e:
            logger.error(f"Error querying knowledge base: {e}")
            raise
