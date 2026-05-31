"""
Episodic Memory - Store and retrieve conversation episodes.

An episode is a summarized chunk of conversation, created when:
1. Time gap > 30 minutes between messages
2. Topic change detected
3. Every N turns (default: 5)
"""

from __future__ import annotations

import logging
from typing import Optional

from memory.sqlite_store import get_store

logger = logging.getLogger("petpal.memory.episodic")


class EpisodicMemory:
    """Manages episodic memory for pets."""

    def __init__(self):
        self.store = get_store()

    def save_episode(
        self,
        pet_id: str,
        summary: str,
        participants: list[str] = None,
        emotion_snapshot: dict = None,
        importance: float = 0.5,
        turn_count: int = 1,
    ) -> str:
        """Save a new episode."""
        return self.store.save_episode(
            pet_id=pet_id,
            summary=summary,
            participants=participants,
            emotion_snapshot=emotion_snapshot,
            importance=importance,
            turn_count=turn_count,
        )

    def get_recent(self, pet_id: str, limit: int = 10) -> list[dict]:
        """Get recent episodes."""
        return self.store.get_recent_episodes(pet_id, limit)

    def get_by_time_range(self, pet_id: str, hours: float = 24) -> list[dict]:
        """Get episodes from the last N hours."""
        return self.store.get_episodes_by_time_range(pet_id, hours)

    def save_message(
        self,
        pet_id: str,
        sender: str,
        text: str,
        emotion: str = "",
        session_id: str = "",
    ) -> str:
        """Save a raw conversation message."""
        return self.store.save_message(pet_id, sender, text, emotion, session_id)

    def get_recent_messages(self, pet_id: str, limit: int = 50) -> list[dict]:
        """Get recent conversation messages."""
        return self.store.get_recent_messages(pet_id, limit)

    def format_context(self, pet_id: str, max_episodes: int = 5) -> str:
        """
        Format recent episodes as context string for LLM prompts.
        This is used by the context_builder to inject memory into prompts.
        """
        episodes = self.get_recent(pet_id, max_episodes)
        if not episodes:
            return "（还没有过去的记忆）"

        lines = ["过去的记忆："]
        for ep in episodes:
            importance_marker = "⭐" if ep.get("importance", 0.5) > 0.7 else "  "
            lines.append(f"  {importance_marker} {ep['summary']}")

        return "\n".join(lines)
