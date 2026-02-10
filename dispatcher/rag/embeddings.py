"""
Ollama Embedding Client

Async client for generating embeddings via Ollama's embedding endpoint.
Uses nomic-embed-text model (768 dimensions) by default.
"""

import httpx
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class EmbeddingResponse:
    """Response from embedding request."""
    embedding: List[float]
    model: str
    total_duration: Optional[int] = None


class EmbeddingClient:
    """
    Async client for Ollama's embedding API.

    Uses the /api/embeddings endpoint for generating vector embeddings.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "nomic-embed-text",
        timeout: int = 60
    ):
        """
        Initialize the embedding client.

        Args:
            base_url: Ollama server URL
            model: Embedding model name (default: nomic-embed-text)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    async def embed(self, text: str) -> EmbeddingResponse:
        """
        Generate embedding for a single text.

        Args:
            text: Text to embed

        Returns:
            EmbeddingResponse with embedding vector
        """
        payload = {
            "model": self.model,
            "prompt": text
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/embeddings",
                json=payload
            )
            response.raise_for_status()
            data = response.json()

        return EmbeddingResponse(
            embedding=data.get("embedding", []),
            model=self.model,
            total_duration=data.get("total_duration")
        )

    async def embed_batch(self, texts: List[str]) -> List[EmbeddingResponse]:
        """
        Generate embeddings for multiple texts.

        Note: Ollama doesn't have native batch embedding, so we process sequentially.
        For better performance with large batches, consider using asyncio.gather.

        Args:
            texts: List of texts to embed

        Returns:
            List of EmbeddingResponse objects
        """
        results = []
        for text in texts:
            result = await self.embed(text)
            results.append(result)
        return results

    async def embed_batch_parallel(self, texts: List[str], max_concurrent: int = 5) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in parallel.

        Args:
            texts: List of texts to embed
            max_concurrent: Maximum concurrent requests

        Returns:
            List of embedding vectors (just the vectors, not full responses)
        """
        import asyncio

        semaphore = asyncio.Semaphore(max_concurrent)

        async def embed_with_semaphore(text: str) -> List[float]:
            async with semaphore:
                response = await self.embed(text)
                return response.embedding

        embeddings = await asyncio.gather(
            *[embed_with_semaphore(text) for text in texts]
        )
        return list(embeddings)

    async def check_model_available(self) -> bool:
        """
        Check if the embedding model is available.

        Returns:
            True if model is available, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                if response.status_code != 200:
                    return False
                data = response.json()
                models = [m["name"] for m in data.get("models", [])]
                # Check for exact match or model with tag
                return any(
                    m == self.model or m.startswith(f"{self.model}:")
                    for m in models
                )
        except Exception:
            return False
