"""
Vector Store - ChromaDB wrapper for vector storage and similarity search.

Two collections:
- episode_vectors: Stores embeddings of conversation episode summaries
- fact_vectors: Stores embeddings of extracted atomic facts

Persistent storage at backend/data/chroma/

Graceful degradation: if chromadb is not installed, all operations log a
warning and return empty results.
"""

from __future__ import annotations

import logging
import uuid
from pathlib import Path
from typing import Optional

logger = logging.getLogger("petpal.memory.vector")

# Module-level flag
_HAS_CHROMADB = False

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    _HAS_CHROMADB = True
except ImportError:
    logger.warning(
        "chromadb not installed. Vector operations will return empty results. "
        "Install with: pip install chromadb>=0.5.0"
    )

# Default persistence directory
DEFAULT_CHROMA_DIR = Path(__file__).parent.parent / "data" / "chroma"

# Collection names
EPISODE_COLLECTION = "episode_vectors"
FACT_COLLECTION = "fact_vectors"


class VectorStore:
    """
    ChromaDB-based vector store for episode and fact embeddings.

    Usage:
        vs = VectorStore()
        vs.add_episode("ep_01", "主人今天很开心", embedding, {"pet_id": "cat_01"})
        results = vs.search_episodes(query_embedding, pet_id="cat_01", top_k=5)
    """

    def __init__(self, persist_dir: Optional[str] = None):
        self._available = _HAS_CHROMADB
        self._client = None
        self._episode_collection = None
        self._fact_collection = None

        if not self._available:
            logger.warning("ChromaDB not available; vector store is in degraded mode (no-op)")
            return

        persist_path = persist_dir or str(DEFAULT_CHROMA_DIR)
        try:
            self._client = chromadb.PersistentClient(
                path=persist_path,
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=False,
                ),
            )
            logger.info(f"ChromaDB initialized at {persist_path}")
        except Exception as e:
            self._available = False
            logger.error(f"Failed to initialize ChromaDB: {e}")
            return

        # Get or create collections
        try:
            self._episode_collection = self._client.get_or_create_collection(
                name=EPISODE_COLLECTION,
                metadata={"hnsw:space": "cosine"},
            )
            self._fact_collection = self._client.get_or_create_collection(
                name=FACT_COLLECTION,
                metadata={"hnsw:space": "cosine"},
            )
            logger.info("Vector collections ready")
        except Exception as e:
            self._available = False
            logger.error(f"Failed to create collections: {e}")

    @property
    def available(self) -> bool:
        """Whether ChromaDB is available and initialized."""
        return self._available

    # ==================== Episode Vectors ====================

    def add_episode(
        self,
        episode_id: str,
        text: str,
        embedding: list[float],
        metadata: Optional[dict] = None,
    ) -> bool:
        """
        Add an episode embedding to the vector store.

        Args:
            episode_id: Unique episode ID (matches SQLite row)
            text: The episode summary text
            embedding: 512-dim float vector
            metadata: Additional metadata (pet_id, timestamp, importance, etc.)

        Returns:
            True if successful, False if degraded
        """
        if not self._available:
            logger.debug("Vector store unavailable, skipping add_episode")
            return False

        meta = dict(metadata or {})
        meta["text"] = text

        try:
            self._episode_collection.add(
                ids=[episode_id],
                embeddings=[embedding],
                metadatas=[meta],
            )
            return True
        except Exception as e:
            logger.error(f"Failed to add episode vector: {e}")
            return False

    def add_fact(
        self,
        fact_id: str,
        text: str,
        embedding: list[float],
        metadata: Optional[dict] = None,
    ) -> bool:
        """
        Add a fact embedding to the vector store.

        Args:
            fact_id: Unique fact ID (matches SQLite row)
            text: The fact text
            embedding: 512-dim float vector
            metadata: Additional metadata (pet_id, category, confidence, etc.)

        Returns:
            True if successful, False if degraded
        """
        if not self._available:
            logger.debug("Vector store unavailable, skipping add_fact")
            return False

        meta = dict(metadata or {})
        meta["text"] = text

        try:
            self._fact_collection.add(
                ids=[fact_id],
                embeddings=[embedding],
                metadatas=[meta],
            )
            return True
        except Exception as e:
            logger.error(f"Failed to add fact vector: {e}")
            return False

    # ==================== Search ====================

    def search_episodes(
        self,
        query_embedding: list[float],
        pet_id: Optional[str] = None,
        top_k: int = 5,
    ) -> list[dict]:
        """
        Search episode vectors by similarity.

        Args:
            query_embedding: Query vector
            pet_id: Filter by pet_id (optional)
            top_k: Number of results to return

        Returns:
            List of dicts with keys: id, text, pet_id, score, metadata
        """
        if not self._available:
            logger.debug("Vector store unavailable, returning empty episode results")
            return []

        where = {"pet_id": pet_id} if pet_id else None

        try:
            results = self._episode_collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, 100),
                where=where,
            )
            return self._format_results(results)
        except Exception as e:
            logger.error(f"Episode vector search failed: {e}")
            return []

    def search_facts(
        self,
        query_embedding: list[float],
        pet_id: Optional[str] = None,
        top_k: int = 5,
    ) -> list[dict]:
        """
        Search fact vectors by similarity.

        Args:
            query_embedding: Query vector
            pet_id: Filter by pet_id (optional)
            top_k: Number of results to return

        Returns:
            List of dicts with keys: id, text, pet_id, score, metadata
        """
        if not self._available:
            logger.debug("Vector store unavailable, returning empty fact results")
            return []

        where = {"pet_id": pet_id} if pet_id else None

        try:
            results = self._fact_collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, 100),
                where=where,
            )
            return self._format_results(results)
        except Exception as e:
            logger.error(f"Fact vector search failed: {e}")
            return []

    # ==================== Utility ====================

    def get_episode_embedding(self, episode_id: str) -> Optional[list[float]]:
        """Get the embedding for a specific episode."""
        if not self._available:
            return None
        try:
            result = self._episode_collection.get(ids=[episode_id])
            if result and result["embeddings"]:
                return result["embeddings"][0]
            return None
        except Exception:
            return None

    def get_fact_embedding(self, fact_id: str) -> Optional[list[float]]:
        """Get the embedding for a specific fact."""
        if not self._available:
            return None
        try:
            result = self._fact_collection.get(ids=[fact_id])
            if result and result["embeddings"]:
                return result["embeddings"][0]
            return None
        except Exception:
            return None

    def delete_episode(self, episode_id: str) -> bool:
        """Delete an episode vector."""
        if not self._available:
            return False
        try:
            self._episode_collection.delete(ids=[episode_id])
            return True
        except Exception as e:
            logger.error(f"Failed to delete episode vector: {e}")
            return False

    def delete_fact(self, fact_id: str) -> bool:
        """Delete a fact vector."""
        if not self._available:
            return False
        try:
            self._fact_collection.delete(ids=[fact_id])
            return True
        except Exception as e:
            logger.error(f"Failed to delete fact vector: {e}")
            return False

    def count(self, collection: str = EPISODE_COLLECTION) -> int:
        """Get count of vectors in a collection."""
        if not self._available:
            return 0
        try:
            col = self._episode_collection if collection == EPISODE_COLLECTION else self._fact_collection
            return col.count()
        except Exception:
            return 0

    @staticmethod
    def _format_results(results) -> list[dict]:
        """Format ChromaDB query results into a list of dicts."""
        formatted = []
        if not results or not results["ids"]:
            return formatted

        for i in range(len(results["ids"][0])):
            meta = {}
            if results["metadatas"] and results["metadatas"][0]:
                meta = dict(results["metadatas"][0][i])

            text = meta.pop("text", "") if meta else ""

            entry = {
                "id": results["ids"][0][i],
                "text": text,
                "score": results["distances"][0][i] if results.get("distances") else 0.0,
                "metadata": meta,
            }
            formatted.append(entry)

        return formatted


# Singleton
_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    """Get or create the singleton VectorStore."""
    global _store
    if _store is None:
        _store = VectorStore()
    return _store