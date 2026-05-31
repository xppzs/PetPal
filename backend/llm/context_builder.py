"""
Context Builder - Assembles LLM prompt context from memory.

Combines:
1. Recent episodic memories (conversation summaries)
2. User profile (name, interests, preferences)
3. Atomic facts (extracted knowledge)
4. Active foresight predictions
5. Current emotion state
"""

from __future__ import annotations

import logging

from memory.memory_manager import get_memory_manager

logger = logging.getLogger("petpal.context")


class ContextBuilder:
    """Builds context strings for LLM prompts from memory."""

    def __init__(self):
        self.memory = get_memory_manager()

    def build_context(self, pet_id: str, max_tokens: int = 500) -> str:
        """
        Build a complete context block for injection into LLM prompts.

        This includes:
        - Memory context (episodes, facts, profile)
        - Truncated to approximately max_tokens
        """
        raw_context = self.memory.build_context(pet_id)

        # Rough token estimation (Chinese: ~2 chars per token)
        max_chars = max_tokens * 2
        if len(raw_context) > max_chars:
            raw_context = raw_context[:max_chars] + "..."

        return raw_context

    def build_pet_to_pet_context(
        self,
        speaker_id: str,
        listener_id: str,
        speaker_name: str,
        listener_name: str,
        relationship_desc: str,
    ) -> str:
        """Build context for pet-to-pet conversation."""
        memory_context = self.build_context(speaker_id, max_tokens=300)

        return (
            f"你的记忆：\n{memory_context}\n\n"
            f"你正在和{listener_name}聊天。\n"
            f"你们的关系：{relationship_desc}\n"
            f"保持你的性格特点，自然地与{listener_name}交流。"
        )
