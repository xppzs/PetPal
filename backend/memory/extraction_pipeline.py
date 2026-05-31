"""
Extraction Pipeline - LLM-driven fact extraction and episode summarization.

This module uses the LLM to:
1. Extract structured facts from conversation (preferences, habits, interests, personality)
2. Summarize conversation episodes with importance scoring
3. Deduplicate facts via embedding cosine similarity
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from typing import Optional

from llm.llm_client import llm_client
from llm.embedding_client import get_embedding_client
from memory.sqlite_store import get_store
from memory.vector_store import get_vector_store

logger = logging.getLogger("petpal.memory.extraction")

# Fact extraction prompt
FACT_EXTRACTION_PROMPT = """你是一个宠物AI的记忆分析系统。你的任务是从对话中提取关于主人的重要事实。

请分析以下对话，提取有意义的事实信息。只提取那些有明确证据的事实，不要猜测。

事实类别：
1. preferences - 主人的喜好/偏好（喜欢的食物、颜色、活动等）
2. habits - 主人的习惯/日常活动
3. interests - 主人的兴趣/爱好
4. personality - 主人的性格特征洞察
5. relationships - 主人提到的人际关系
6. general - 其他重要信息

请以JSON数组格式返回，每个事实包含：
- "fact": 事实描述（简洁明确的一句话）
- "category": 类别（如 preferences, habits 等）
- "confidence": 置信度 (0.0-1.0)
- "evidence": 对话中支持这个事实的具体引用

示例输出：
[
  {{
    "fact": "主人喜欢喝咖啡",
    "category": "preferences",
    "confidence": 0.9,
    "evidence": "主人说'每天早上都要喝一杯咖啡'"
  }}
]

如果没有发现新的事实，返回空数组 []。

只输出JSON，不要包含其他文字。
"""

# Episode summarization prompt
EPISODE_SUMMARIZATION_PROMPT = """你是一个宠物AI的记忆分析系统。你的任务是将一段对话总结成一个记忆片段。

请分析以下对话，生成一个简洁但信息丰富的摘要。

请以JSON格式返回：
- "summary": 对话摘要（1-2句话，中文）
- "importance": 重要性分数 (0.0-1.0)，基于：
  * 是否提到了主人的个人信息（名字、工作、喜好等）
  * 是否有强烈的情感表达
  * 是否涉及未来计划或重要事件
  * 是否分享了秘密或私密话题
- "topics": 对话涉及的话题列表
- "emotion_snapshot": 对话中的整体情绪状态 {"valence": 0.5, "arousal": 0.3}

示例输出：
{{
  "summary": "主人分享了工作中的烦恼，说最近项目压力很大，但晚上吃了喜欢的火锅后心情好转了",
  "importance": 0.7,
  "topics": ["工作", "压力", "火锅"],
  "emotion_snapshot": {{"valence": -0.2, "arousal": 0.6}}
}}

只输出JSON，不要包含其他文字。
"""

# Cosine similarity threshold for deduplication
DEDUP_THRESHOLD = 0.92

# Max turns between fact extraction
FACT_EXTRACTION_INTERVAL = 10


class ExtractionPipeline:
    """
    LLM-driven extraction pipeline for facts and episode summaries.

    Usage:
        pipeline = ExtractionPipeline()
        facts = await pipeline.extract_facts("cat_01", messages)
        summary = await pipeline.summarize_episode("cat_01", messages)
    """

    def __init__(self):
        self.embedder = get_embedding_client()
        self.vector_store = get_vector_store()
        self.store = get_store()

    async def extract_facts(
        self,
        pet_id: str,
        messages: list[dict],
    ) -> list[dict]:
        """
        Extract structured facts from a conversation using LLM.

        Args:
            pet_id: The pet's ID
            messages: List of message dicts with 'role' and 'content'

        Returns:
            List of fact dicts with fact, category, confidence, evidence
        """
        # Format conversation for the LLM
        conversation_text = self._format_conversation(messages)
        if not conversation_text.strip():
            return []

        try:
            response = await llm_client.chat(
                system_prompt=FACT_EXTRACTION_PROMPT,
                user_message=f"对话内容：\n{conversation_text}",
                temperature=0.3,
                max_tokens=1024,
            )

            facts = self._parse_json_response(response)
            if not facts:
                return []

            # Process and deduplicate each fact
            saved_facts = []
            for fact_data in facts:
                fact_text = fact_data.get("fact", "").strip()
                if not fact_text or len(fact_text) < 5:
                    continue

                # Check for duplicates
                if self._is_duplicate_fact(pet_id, fact_text):
                    # Update last_confirmed_at instead of creating new
                    self._update_fact_confirmation(pet_id, fact_text)
                    logger.debug(f"Fact already exists (updated confirmation): {fact_text[:40]}")
                    continue

                # Embed the fact
                embedding = self.embedder.embed(fact_text)

                # Save to SQLite
                fact_id = self.store.save_fact(
                    pet_id=pet_id,
                    fact=fact_text,
                    category=fact_data.get("category", "general"),
                    confidence=fact_data.get("confidence", 0.7),
                )

                # Save vector
                metadata = {
                    "pet_id": pet_id,
                    "category": fact_data.get("category", "general"),
                    "confidence": str(fact_data.get("confidence", 0.7)),
                    "timestamp": str(time.time()),
                }
                self.vector_store.add_fact(
                    fact_id=fact_id,
                    text=fact_text,
                    embedding=embedding,
                    metadata=metadata,
                )

                saved_facts.append(fact_data)
                logger.info(f"Extracted fact for {pet_id}: {fact_text[:50]} (category={fact_data.get('category')})")

            return saved_facts

        except Exception as e:
            logger.error(f"Fact extraction failed: {e}")
            return []

    async def summarize_episode(
        self,
        pet_id: str,
        messages: list[dict],
    ) -> dict:
        """
        Summarize a conversation episode using LLM.

        Args:
            pet_id: The pet's ID
            messages: List of message dicts with 'role' and 'content'

        Returns:
            Dict with summary, importance, topics, emotion_snapshot
        """
        conversation_text = self._format_conversation(messages)
        if not conversation_text.strip():
            return {
                "summary": "（对话内容为空）",
                "importance": 0.3,
                "topics": [],
                "emotion_snapshot": {"valence": 0.0, "arousal": 0.0},
            }

        try:
            response = await llm_client.chat(
                system_prompt=EPISODE_SUMMARIZATION_PROMPT,
                user_message=f"对话内容：\n{conversation_text}",
                temperature=0.3,
                max_tokens=512,
            )

            result = self._parse_json_response(response)
            if not result or "summary" not in result:
                # Fallback to simple summary
                return self._fallback_summary(messages)

            # Ensure required fields
            result.setdefault("importance", 0.5)
            result.setdefault("topics", [])
            result.setdefault("emotion_snapshot", {"valence": 0.0, "arousal": 0.0})

            return result

        except Exception as e:
            logger.error(f"Episode summarization failed: {e}")
            return self._fallback_summary(messages)

    def _is_duplicate_fact(self, pet_id: str, fact_text: str) -> bool:
        """
        Check if a fact is a duplicate by cosine similarity.

        Args:
            pet_id: The pet's ID
            fact_text: The new fact text

        Returns:
            True if a similar fact already exists
        """
        embedding = self.embedder.embed(fact_text)

        # Check if embedder returned zero vector (degraded mode)
        if all(v == 0.0 for v in embedding):
            # Degraded mode: check by exact text match
            existing = self.store.get_facts(pet_id, limit=50)
            for fact in existing:
                if self._text_similarity(fact["fact"], fact_text) > 0.85:
                    return True
            return False

        # Use vector search for duplicate detection
        results = self.vector_store.search_facts(
            query_embedding=embedding,
            pet_id=pet_id,
            top_k=3,
        )

        for result in results:
            # ChromaDB cosine distance: 0 = identical, 2 = opposite
            # Convert to similarity: 1 - distance (for cosine, distance is 1 - similarity)
            similarity = 1.0 - result.get("score", 1.0)
            if similarity >= DEDUP_THRESHOLD:
                return True

        return False

    def _update_fact_confirmation(self, pet_id: str, fact_text: str):
        """
        Update last_confirmed_at for an existing fact that matches.

        Args:
            pet_id: The pet's ID
            fact_text: The fact text to match
        """
        # Use approximate text matching to find the existing fact
        existing = self.store.get_facts(pet_id, limit=50)
        best_match = None
        best_score = 0.0

        for fact in existing:
            score = self._text_similarity(fact["fact"], fact_text)
            if score > best_score:
                best_score = score
                best_match = fact

        if best_match and best_score > 0.8:
            # Update last_confirmed_at
            import sqlite3
            try:
                self.store.conn.execute(
                    "UPDATE atomic_facts SET last_confirmed_at = ? WHERE id = ?",
                    (time.time(), best_match["id"]),
                )
                self.store.conn.commit()
            except Exception as e:
                logger.warning(f"Failed to update fact confirmation: {e}")

    def _format_conversation(self, messages: list[dict]) -> str:
        """Format messages for LLM consumption."""
        lines = []
        for msg in messages[-20:]:  # Last 20 messages max
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            lines.append(f"[{role}]: {content}")
        return "\n".join(lines)

    def _parse_json_response(self, response: str):
        """Parse JSON from LLM response, handling markdown code blocks."""
        text = response.strip()

        # Remove markdown code block if present
        if text.startswith("```"):
            lines = text.split("\n")
            start = 0
            for i, line in enumerate(lines):
                if line.strip().startswith("```"):
                    start = i + 1
                    break
            end = len(lines)
            for i in range(len(lines) - 1, start - 1, -1):
                if lines[i].strip().startswith("```"):
                    end = i
                    break
            text = "\n".join(lines[start:end]).strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse JSON from LLM response: {text[:100]}")
            return None

    def _fallback_summary(self, messages: list[dict]) -> dict:
        """Fallback summary when LLM extraction fails."""
        user_msgs = [m for m in messages if m.get("role") == "user"]
        pet_msgs = [m for m in messages if m.get("role") == "assistant"]

        # Simple heuristic
        total_msgs = len(messages)
        all_text = " ".join(m.get("content", "") for m in messages)

        importance = 0.4
        important_keywords = ["喜欢", "讨厌", "名字", "工作", "学习", "梦想", "秘密"]
        for kw in important_keywords:
            if kw in all_text:
                importance += 0.1
        importance = min(1.0, importance)

        return {
            "summary": f"和主人聊了{total_msgs}轮对话（{len(user_msgs)}条用户消息）",
            "importance": importance,
            "topics": [],
            "emotion_snapshot": {"valence": 0.0, "arousal": 0.3},
        }

    @staticmethod
    def _text_similarity(a: str, b: str) -> float:
        """Simple character-level text similarity (fallback when vector unavailable)."""
        if not a or not b:
            return 0.0

        # Use set-based Jaccard similarity on character bigrams
        def bigrams(s: str) -> set:
            return {s[i:i+2] for i in range(len(s)-1)}

        grams_a = bigrams(a)
        grams_b = bigrams(b)

        if not grams_a or not grams_b:
            return 0.0

        intersection = grams_a & grams_b
        union = grams_a | grams_b
        return len(intersection) / len(union)


# Singleton
_pipeline: Optional[ExtractionPipeline] = None


def get_extraction_pipeline() -> ExtractionPipeline:
    """Get or create the singleton ExtractionPipeline."""
    global _pipeline
    if _pipeline is None:
        _pipeline = ExtractionPipeline()
    return _pipeline