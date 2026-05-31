"""
Memory Manager - Facade pattern for all memory operations.

Single entry point for the pet agent to interact with the memory system.
Coordinates between episodic memory, semantic memory, user profile,
relationships, and foresight.
"""

from __future__ import annotations

import logging
import time
from typing import Optional

from memory.episodic_memory import EpisodicMemory
from memory.sqlite_store import get_store
from memory.vector_store import get_vector_store, VectorStore
from llm.embedding_client import get_embedding_client, EmbeddingClient

logger = logging.getLogger("petpal.memory")


class MemoryManager:
    """
    Facade for the entire memory system.

    Usage:
        mm = MemoryManager()
        mm.save_message("cat_01", "user", "你好")
        mm.save_message("cat_01", "pet", "哼，你好。")
        context = mm.build_context("cat_01")
    """

    def __init__(self):
        self.store = get_store()
        self.episodic = EpisodicMemory()
        self.vector_store: VectorStore = get_vector_store()
        self.embedder: EmbeddingClient = get_embedding_client()
        self._message_counters: dict[str, int] = {}

    def save_message(
        self,
        pet_id: str,
        sender: str,
        text: str,
        emotion: str = "",
    ):
        """
        Save a conversation message and trigger memory extraction if needed.
        """
        self.episodic.save_message(pet_id, sender, text, emotion)

        # Track message count for periodic extraction
        self._message_counters[pet_id] = self._message_counters.get(pet_id, 0) + 1

    def build_context(self, pet_id: str, max_episodes: int = 5) -> str:
        """
        Build a memory context string for LLM prompts.
        Uses hybrid search when available for more relevant results.

        Combines episodic memory, user profile, relevant facts, and foresight.
        """
        parts = []

        # Try hybrid search for top relevant episodes (Phase 3)
        top_episodes = []
        try:
            top_episodes = self.hybrid_search(pet_id, "", top_k=max_episodes)
        except Exception:
            pass

        if top_episodes:
            episode_lines = ["过去的记忆："]
            for ep in top_episodes[:max_episodes]:
                text = ep.get("text") or ep.get("summary", "")
                importance = ep.get("importance", 0.5)
                if isinstance(importance, str):
                    importance = float(importance)
                marker = "⭐" if importance > 0.7 else "  "
                episode_lines.append(f"  {marker} {text[:100]}")
            parts.append("\n".join(episode_lines))
        else:
            # Fallback to simple recent episodes
            episode_context = self.episodic.format_context(pet_id, max_episodes)
            if episode_context and episode_context != "（还没有过去的记忆）":
                parts.append(episode_context)

        # User profile
        profile = self.store.get_user_profile(pet_id)
        if profile.get("name"):
            profile_parts = [f"主人名字：{profile['name']}"]
            if profile.get("interests"):
                profile_parts.append(f"兴趣爱好：{'、'.join(profile['interests'][:5])}")
            if profile.get("preferences"):
                prefs = [f"{p}" for p in profile["preferences"][:5]]
                profile_parts.append(f"偏好：{'、'.join(prefs)}")
            parts.append("关于主人：" + "；".join(profile_parts))

        # Atomic facts (try hybrid search, fallback to recent)
        try:
            fact_results = self.hybrid_search(pet_id, "", top_k=5, search_facts_only=True)
        except Exception:
            fact_results = []

        if fact_results:
            fact_lines = [f"  - {r.get('text') or r.get('fact', '')}" for r in fact_results[:5]]
            parts.append("知道的事实：\n" + "\n".join(fact_lines))
        else:
            facts = self.store.get_facts(pet_id, limit=5)
            if facts:
                fact_lines = [f"  - {f['fact']}" for f in facts]
                parts.append("知道的事实：\n" + "\n".join(fact_lines))

        # Foresight
        foresights = self.store.get_active_foresights(pet_id, limit=3)
        if foresights:
            fs_lines = [f"  - {f['prediction']}" for f in foresights]
            parts.append("预测：\n" + "\n".join(fs_lines))

        if not parts:
            return "（这是第一次对话，还没有记忆）"

        return "\n\n".join(parts)

    def hybrid_search(
        self,
        pet_id: str,
        query: str,
        top_k: int = 10,
        search_facts_only: bool = False,
    ) -> list[dict]:
        """
        Hybrid search combining vector similarity and FTS5 keyword matching.

        Uses Reciprocal Rank Fusion (RRF) to merge results from both sources,
        then reranks by a weighted combination of recency, importance, and relevance.

        Gracefully degrades if vector store or FTS5 is unavailable.

        Args:
            pet_id: Filter by pet
            query: Search query (string). Empty string returns only vector results.
            top_k: Number of final results to return
            search_facts_only: If True, only search facts (not episodes)

        Returns:
            List of result dicts with keys: id, text, score, source, type, metadata
        """
        # If no query provided, just use vector similarity with empty query
        if not query:
            return self._vector_only_search(pet_id, top_k, search_facts_only)

        query_embedding = self.embedder.embed(query)
        # Check if embedder is degraded
        is_degraded = all(v == 0.0 for v in query_embedding)

        # Phase 1: Gather candidates from both sources
        candidates = {}  # id -> candidate dict
        k = 60  # RRF constant

        # --- Vector search (episodes) ---
        if not search_facts_only and self.vector_store.available and not is_degraded:
            try:
                vec_episodes = self.vector_store.search_episodes(
                    query_embedding=query_embedding,
                    pet_id=pet_id,
                    top_k=top_k * 3,
                )
                for rank, ep in enumerate(vec_episodes):
                    eid = ep["id"]
                    candidates[eid] = {
                        "id": eid,
                        "text": ep.get("text", ""),
                        "type": "episode",
                        "source": "vector",
                        "vector_rank": rank,
                        "fts_rank": None,
                        "metadata": ep.get("metadata", {}),
                        "score": 1.0 - ep.get("score", 1.0),  # convert distance to similarity
                    }
            except Exception as e:
                logger.warning(f"Vector episode search failed: {e}")

        # --- Vector search (facts) ---
        if self.vector_store.available and not is_degraded:
            try:
                vec_facts = self.vector_store.search_facts(
                    query_embedding=query_embedding,
                    pet_id=pet_id,
                    top_k=top_k * 3,
                )
                for rank, f in enumerate(vec_facts):
                    fid = f["id"]
                    candidates[fid] = {
                        "id": fid,
                        "text": f.get("text", ""),
                        "type": "fact",
                        "source": "vector",
                        "vector_rank": rank,
                        "fts_rank": None,
                        "metadata": f.get("metadata", {}),
                        "score": 1.0 - f.get("score", 1.0),
                    }
            except Exception as e:
                logger.warning(f"Vector fact search failed: {e}")

        # --- FTS5 search (episodes) ---
        if not search_facts_only:
            try:
                fts_episodes = self.store.search_episodes_fts(
                    pet_id=pet_id,
                    query=query,
                    limit=top_k * 3,
                )
                for rank, ep in enumerate(fts_episodes):
                    eid = ep["id"]
                    if eid in candidates:
                        candidates[eid]["fts_rank"] = rank
                        candidates[eid]["source"] = "hybrid"
                    else:
                        candidates[eid] = {
                            "id": eid,
                            "text": ep.get("summary", ""),
                            "type": "episode",
                            "source": "fts",
                            "vector_rank": None,
                            "fts_rank": rank,
                            "metadata": {
                                "pet_id": ep.get("pet_id"),
                                "importance": ep.get("importance", 0.5),
                                "timestamp": ep.get("timestamp", 0),
                            },
                            "score": 0.0,
                        }
            except Exception as e:
                logger.warning(f"FTS5 episode search failed: {e}")

        # --- FTS5 search (facts) ---
        try:
            fts_facts = self.store.search_facts_fts(
                pet_id=pet_id,
                query=query,
                limit=top_k * 3,
            )
            for rank, f in enumerate(fts_facts):
                fid = f["id"]
                if fid in candidates:
                    candidates[fid]["fts_rank"] = rank
                    candidates[fid]["source"] = "hybrid"
                else:
                    candidates[fid] = {
                        "id": fid,
                        "text": f.get("fact", ""),
                        "type": "fact",
                        "source": "fts",
                        "vector_rank": None,
                        "fts_rank": rank,
                        "metadata": {
                            "pet_id": f.get("pet_id"),
                            "category": f.get("category"),
                            "confidence": f.get("confidence", 0.5),
                            "timestamp": f.get("created_at", 0),
                        },
                        "score": 0.0,
                    }
        except Exception as e:
            logger.warning(f"FTS5 fact search failed: {e}")

        if not candidates:
            return []

        # Phase 2: RRF scoring
        for cid, c in candidates.items():
            rrf_score = 0.0

            # Vector rank contribution
            if c["vector_rank"] is not None:
                rrf_score += 1.0 / (k + c["vector_rank"] + 1)

            # FTS5 rank contribution
            if c["fts_rank"] is not None:
                rrf_score += 1.0 / (k + c["fts_rank"] + 1)

            c["rrf_score"] = rrf_score

        # Phase 3: Rerank by weighted combination
        now = time.time()
        for cid, c in candidates.items():
            meta = c.get("metadata", {})

            # Recency score (0-1): how recent is this memory
            ts = float(meta.get("timestamp", 0) or meta.get("created_at", 0) or 0)
            recency = 0.0
            if ts > 0:
                age_hours = (now - ts) / 3600
                recency = max(0.0, 1.0 - age_hours / 168.0)  # Decay over 1 week

            # Importance score (0-1)
            importance = float(meta.get("importance", 0.5) or 0.5)
            if isinstance(importance, str):
                importance = float(importance)

            # Relevance = RRF score
            relevance = min(1.0, c.get("rrf_score", 0.0) * 10.0)

            # Weighted combination
            c["rerank_score"] = recency * 0.6 + importance * 0.3 + relevance * 0.1

        # Sort by rerank score descending
        ranked = sorted(candidates.values(), key=lambda x: x["rerank_score"], reverse=True)

        # Return top_k
        return ranked[:top_k]

    def _vector_only_search(self, pet_id: str, top_k: int, facts_only: bool) -> list[dict]:
        """Fallback search using only vector similarity (no text query)."""
        results = []

        if not facts_only and self.vector_store.available:
            # Use a generic empty/neutral embedding to get recent episodes
            try:
                neutral_embed = self.embedder.embed("最近的回忆")
                vec_eps = self.vector_store.search_episodes(neutral_embed, pet_id, top_k=top_k)
                for ep in vec_eps:
                    meta = ep.get("metadata", {})
                    results.append({
                        "id": ep["id"],
                        "text": ep.get("text", ""),
                        "type": "episode",
                        "source": "vector",
                        "score": 1.0 - ep.get("score", 1.0),
                        "metadata": meta,
                    })
            except Exception:
                pass

        if self.vector_store.available:
            try:
                neutral_embed = self.embedder.embed("关于主人的事实")
                vec_facts = self.vector_store.search_facts(neutral_embed, pet_id, top_k=top_k)
                for f in vec_facts:
                    meta = f.get("metadata", {})
                    results.append({
                        "id": f["id"],
                        "text": f.get("text", ""),
                        "type": "fact",
                        "source": "vector",
                        "score": 1.0 - f.get("score", 1.0),
                        "metadata": meta,
                    })
            except Exception:
                pass

        # Sort by score descending
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def should_extract_episode(self, pet_id: str) -> bool:
        """Check if we should extract a new episode (every 5 messages)."""
        count = self._message_counters.get(pet_id, 0)
        return count > 0 and count % 5 == 0

    def should_extract_facts(self, pet_id: str) -> bool:
        """Check if we should extract facts (every 10 messages)."""
        count = self._message_counters.get(pet_id, 0)
        return count > 0 and count % 10 == 0

    def get_stats(self, pet_id: str) -> dict:
        """Get memory statistics including vector store counts."""
        stats = self.store.get_stats(pet_id)
        # Add vector store stats
        stats["vector_episodes"] = self.vector_store.count("episode_vectors") if self.vector_store.available else 0
        stats["vector_facts"] = self.vector_store.count("fact_vectors") if self.vector_store.available else 0
        return stats

    def update_user_profile(self, pet_id: str, patch: dict, reason: str = "auto_extraction"):
        """Apply an incremental patch to the user profile with audit trail."""
        self.store.patch_user_profile(pet_id, patch, change_reason=reason)

    def get_user_profile(self, pet_id: str) -> dict:
        """Get the full user profile."""
        return self.store.get_user_profile(pet_id)

    def get_recent_messages(self, pet_id: str, limit: int = 50) -> list[dict]:
        """Get recent conversation messages for a pet."""
        return self.store.get_recent_messages(pet_id, limit=limit)


# Singleton
_manager: Optional[MemoryManager] = None


def get_memory_manager() -> MemoryManager:
    """Get or create the singleton MemoryManager."""
    global _manager
    if _manager is None:
        _manager = MemoryManager()
    return _manager
