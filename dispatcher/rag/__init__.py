"""
RAG (Retrieval-Augmented Generation) Module

Provides semantic search capabilities using:
- Ollama embeddings (nomic-embed-text)
- ChromaDB vector store
"""

from .embeddings import EmbeddingClient
from .vectorstore import VectorStore
from .manager import RAGManager

__all__ = ["EmbeddingClient", "VectorStore", "RAGManager"]
