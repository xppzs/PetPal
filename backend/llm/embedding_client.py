"""
Embedding Client - Wrapper for sentence-transformers with BGE-small-zh-v1.5.

Provides text embedding functionality with graceful degradation:
- If sentence-transformers is not installed, returns zero vectors with a warning
- Model is loaded lazily on first call
"""

from __future__ import annotations

import logging
import numpy as np
from typing import Optional

logger = logging.getLogger("petpal.embedding")

# Module-level flag to track availability
_HAS_SENTENCE_TRANSFORMERS = False
_MODEL = None

try:
    from sentence_transformers import SentenceTransformer
    _HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    logger.warning(
        "sentence-transformers not installed. Embedding will return zero vectors. "
        "Install with: pip install sentence-transformers>=3.0.0"
    )

# BGE-small-zh-v1.5 produces 512-dim vectors
EMBEDDING_DIM = 512
MODEL_NAME = "BAAI/bge-small-zh-v1.5"


class EmbeddingClient:
    """Text embedding client with lazy model loading and graceful fallback."""

    def __init__(self, model_name: str = MODEL_NAME):
        self.model_name = model_name
        self._model = None
        self._available = _HAS_SENTENCE_TRANSFORMERS

    def _load_model(self):
        """Load the embedding model on first use."""
        if self._model is not None or not self._available:
            return

        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            self._model = SentenceTransformer(self.model_name)
            logger.info(f"Embedding model loaded (dim={EMBEDDING_DIM})")
        except Exception as e:
            self._available = False
            logger.error(f"Failed to load embedding model '{self.model_name}': {e}")

    @property
    def available(self) -> bool:
        """Whether the embedding model is available for use."""
        return self._available and self._model is not None

    def embed(self, text: str) -> list[float]:
        """
        Embed a single text string into a vector.

        Args:
            text: The text to embed

        Returns:
            A 512-dim float vector (zero vector if model unavailable)
        """
        self._load_model()

        if not self.available:
            logger.debug("Embedding unavailable, returning zero vector")
            return [0.0] * EMBEDDING_DIM

        try:
            embedding = self._model.encode(text, normalize_embeddings=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            return [0.0] * EMBEDDING_DIM

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Embed a batch of texts into vectors.

        Args:
            texts: List of texts to embed

        Returns:
            List of 512-dim float vectors (zero vectors if model unavailable)
        """
        self._load_model()

        if not self.available or not texts:
            logger.debug(f"Embedding unavailable or empty batch, returning zero vectors (n={len(texts)})")
            return [[0.0] * EMBEDDING_DIM for _ in texts]

        try:
            embeddings = self._model.encode(texts, normalize_embeddings=True)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Batch embedding failed: {e}")
            return [[0.0] * EMBEDDING_DIM for _ in texts]


# Singleton
_client: Optional[EmbeddingClient] = None


def get_embedding_client() -> EmbeddingClient:
    """Get or create the singleton EmbeddingClient."""
    global _client
    if _client is None:
        _client = EmbeddingClient()
    return _client