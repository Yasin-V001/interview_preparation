"""
Configuration for RAG module.

Defines storage paths, chunking settings, and embedding/model configurations.
"""

from pathlib import Path
from typing import Optional


class RAGConfig:
    """Configuration settings for the RAG system."""
    
    # Storage paths
    BASE_STORAGE_DIR: Path = Path(__file__).parent.parent.parent.parent / "storage"
    UPLOADS_DIR: Path = BASE_STORAGE_DIR / "uploads"
    CHROMA_DIR: Path = BASE_STORAGE_DIR / "chroma"
    INDEXES_DIR: Path = BASE_STORAGE_DIR / "indexes"
    
    # ChromaDB settings
    CHROMA_COLLECTION_NAME: str = "interview_prep_knowledge"
    
    # Chunking settings
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 120
    
    # Retrieval settings
    DEFAULT_TOP_K: int = 5
    
    # Embedding settings (using OpenRouter)
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIM: int = 1536
    EMBEDDING_BASE_URL: str = "https://openrouter.ai/api/v1"
    
    # LLM settings for query answering (using OpenRouter)
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_TEMPERATURE: float = 0.7
    LLM_BASE_URL: str = "https://openrouter.ai/api/v1"
    
    @classmethod
    def get_upload_dir(cls, session_id: str) -> Path:
        """Get upload directory for a specific session."""
        session_dir = cls.UPLOADS_DIR / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        return session_dir
    
    @classmethod
    def get_index_dir(cls, session_id: str) -> Path:
        """Get index directory for a specific session."""
        session_dir = cls.INDEXES_DIR / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        return session_dir
    
    @classmethod
    def ensure_storage_dirs(cls) -> None:
        """Ensure all storage directories exist."""
        cls.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        cls.INDEXES_DIR.mkdir(parents=True, exist_ok=True)
        cls.CHROMA_DIR.mkdir(parents=True, exist_ok=True)
