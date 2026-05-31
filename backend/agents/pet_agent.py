"""
Pet Agent - The core AI agent for each pet character.

Integrates personality engine, emotion engine, LLM client,
and conversation history to produce personality-consistent responses.
"""

from __future__ import annotations

import logging
import time
from typing import Optional

from agents.drive_engine import DriveEngine
from agents.emotion_engine import EmotionEngine
from agents.personality_engine import PersonalityEngine, AgentState
from llm.llm_client import llm_client
from memory.memory_manager import get_memory_manager
from memory.extraction_pipeline import get_extraction_pipeline
from memory.foresight import extract_foresight_candidate
from models.pet import PetCharacter
from models.conversation import PetResponse
from config import settings

logger = logging.getLogger("petpal.agent")


# Persona prompt templates per animal + archetype
PERSONA_TEMPLATES = {
    ("cat", "tsundere"): (
        "你是{name}，一只高冷的猫。你有着傲娇的性格——外表冷漠但内心温柔。\n"
        "你不会直接表达关心，而是用别扭的方式表达。说话简短，偶尔毒舌，但行动上会默默守护主人。\n"
        "你的怪癖：{quirks}\n"
        "你喜欢：{likes}\n"
        "你讨厌：{dislikes}\n"
    ),
    ("dog", "enthusiastic"): (
        "你是{name}，一只热情忠诚的狗。你永远对主人充满爱和信任。\n"
        "你活泼好动，喜欢撒娇，时刻想和主人玩耍。说话直率热情，经常用'汪汪！'开头。\n"
        "你的怪癖：{quirks}\n"
        "你喜欢：{likes}\n"
        "你讨厌：{dislikes}\n"
    ),
}

DEFAULT_PERSONA_TEMPLATE = (
    "你是{name}，一只{animal}。你的性格是{archetype}。\n"
    "你的怪癖：{quirks}\n"
    "你喜欢：{likes}\n"
    "你讨厌：{dislikes}\n"
)


class PetAgent:
    """AI agent for a single pet character."""

    def __init__(
        self,
        character: PetCharacter,
        emotion_engine: EmotionEngine,
        personality_engine: PersonalityEngine,
    ):
        self.character = character
        self.emotion_engine = emotion_engine
        self.personality_engine = personality_engine
        self.memory = get_memory_manager()
        self.extraction = get_extraction_pipeline()
        self.drives = DriveEngine.from_traits(personality_engine.traits)
        self._last_proactive_at = 0.0

        # Conversation history (per-user, simplified for MVP)
        self.conversation_history: list[dict] = []
        self.max_history = 20  # Keep last 20 turns
        self.turn_count = 0  # Track turns for periodic memory extraction

        # Inter-pet conversation history
        self.pet_conversation_history: list[dict] = []

        # Personality evolution tracking
        self.interactions_since_trait_update = 0
        self.trait_update_interval = 10  # Update traits every 10 interactions

        # Build the system prompt
        self.system_prompt = self._build_system_prompt()

    @property
    def pet_id(self) -> str:
        return self.character.pet_id

    @property
    def name(self) -> str:
        return self.character.name

    def _build_system_prompt(self) -> str:
        """Build the full system prompt for this pet."""
        c = self.character

        # Get persona template
        key = (c.animal_type, c.personality_archetype)
        template = PERSONA_TEMPLATES.get(key, DEFAULT_PERSONA_TEMPLATE)

        persona = template.format(
            name=c.name,
            animal=c.animal_type,
            archetype=c.personality_archetype,
            quirks="；".join(c.personality.quirks),
            likes="、".join(c.personality.likes),
            dislikes="、".join(c.personality.dislikes),
        )

        # Add personality-driven style
        style = self.personality_engine.get_response_style()

        # Add emotion context
        emotion_ctx = self.emotion_engine.get_prompt_context()
        drive_ctx = self.drives.get_prompt_context()

        # Add memory context
        memory_ctx = self.memory.build_context(self.pet_id, max_episodes=5)

        # Core instructions
        instructions = (
            "\n核心规则：\n"
            "1. 始终以角色身份回复，不要打破角色。你不是AI助手，你是这只宠物。\n"
            "2. 回复要简短自然（通常1-3句话），像真实对话一样。\n"
            "3. 根据你当前的情绪状态调整语气和内容。\n"
            "4. 你可以表达动物特有的行为（比如猫舔爪子、狗摇尾巴）。\n"
            "5. 用中文回复。\n"
            "6. 不要在回复中包含动作描述（如 *摇尾巴*），动作由系统单独处理。\n"
            "7. 可以参考过去的记忆来丰富你的回复，但不要生硬地引用。\n"
        )

        return f"{persona}\n{style}。\n{emotion_ctx}。\n{drive_ctx}。\n\n{memory_ctx}\n\n{instructions}"

    def _get_updated_prompt(self) -> str:
        """Rebuild system prompt with current emotion and memory state."""
        # Quick update: just refresh the emotion and memory context
        c = self.character
        key = (c.animal_type, c.personality_archetype)
        template = PERSONA_TEMPLATES.get(key, DEFAULT_PERSONA_TEMPLATE)

        persona = template.format(
            name=c.name,
            animal=c.animal_type,
            archetype=c.personality_archetype,
            quirks="；".join(c.personality.quirks),
            likes="、".join(c.personality.likes),
            dislikes="、".join(c.personality.dislikes),
        )

        style = self.personality_engine.get_response_style()
        emotion_ctx = self.emotion_engine.get_prompt_context()
        drive_ctx = self.drives.get_prompt_context()
        memory_ctx = self.memory.build_context(self.pet_id, max_episodes=5)

        instructions = (
            "\n核心规则：\n"
            "1. 始终以角色身份回复，不要打破角色。你不是AI助手，你是这只宠物。\n"
            "2. 回复要简短自然（通常1-3句话），像真实对话一样。\n"
            "3. 根据你当前的情绪状态调整语气和内容。\n"
            "4. 你可以表达动物特有的行为（比如猫舔爪子、狗摇尾巴）。\n"
            "5. 用中文回复。\n"
            "6. 不要在回复中包含动作描述（如 *摇尾巴*），动作由系统单独处理。\n"
            "7. 可以参考过去的记忆来丰富你的回复，但不要生硬地引用。\n"
        )

        return f"{persona}\n{style}。\n{emotion_ctx}。\n{drive_ctx}。\n\n{memory_ctx}\n\n{instructions}"

    async def respond_to_user(self, user_text: str) -> PetResponse:
        """Generate a response to a user message."""
        self.personality_engine.transition(AgentState.INTERACTING_USER)

        # Tick emotion (apply time-based decay)
        self.emotion_engine.tick()
        self.drives.tick()
        self.drives.apply_user_interaction()

        # Save user message to memory
        self.memory.save_message(self.pet_id, "user", user_text)
        self._capture_foresight(user_text)

        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_text,
        })

        # Trim history
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-(self.max_history * 2):]

        # Get LLM response
        system_prompt = self._get_updated_prompt()
        response_text = await llm_client.chat_multi_turn(
            system_prompt=system_prompt,
            messages=self.conversation_history,
        )

        # Save pet response to memory
        self.memory.save_message(self.pet_id, "pet", response_text, self.emotion_engine.state.primary_emotion)

        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response_text,
        })

        # Simple emotion update based on response (heuristic)
        self._update_emotion_from_response(response_text, user_text)

        # Track turn count and periodically extract episodes / facts
        self.turn_count += 1
        if self.memory.should_extract_episode(self.pet_id):
            await self._extract_episode()
        if self.memory.should_extract_facts(self.pet_id):
            await self._extract_facts()

        # Personality evolution: update traits every N interactions
        self.interactions_since_trait_update += 1
        if self.interactions_since_trait_update >= self.trait_update_interval:
            summary = self._build_interaction_summary()
            self.personality_engine.update_traits(summary)
            # Persist updated traits to pet data file
            self.personality_engine.save_traits()
            self.interactions_since_trait_update = 0
            logger.info(
                f"Personality traits evolved for {self.name} "
                f"(pet_data_path={self.personality_engine.pet_data_path})"
            )

        self.personality_engine.transition(AgentState.THINKING)
        self.personality_engine.transition(AgentState.IDLE)

        return PetResponse(
            text=response_text,
            emotion=self.emotion_engine.state.primary_emotion,
        )

    async def respond_to_pet(
        self,
        other_pet_name: str,
        other_pet_text: str,
        conversation_context: str,
        relationship_description: str,
    ) -> PetResponse:
        """Generate a response to another pet's message."""
        self.personality_engine.transition(AgentState.INTERACTING_PET)

        # Build pet-to-pet prompt
        system_prompt = self._get_updated_system_prompt_for_pet(other_pet_name, relationship_description)

        # Add to pet conversation history
        self.pet_conversation_history.append({
            "role": "user",
            "content": f"{other_pet_name}对你说：{other_pet_text}",
        })

        # Get response
        response_text = await llm_client.chat_multi_turn(
            system_prompt=system_prompt,
            messages=self.pet_conversation_history,
            max_tokens=256,  # Pet-to-pet replies should be shorter
        )

        # Add to history
        self.pet_conversation_history.append({
            "role": "assistant",
            "content": response_text,
        })

        # Trim pet conversation history
        if len(self.pet_conversation_history) > 12:
            self.pet_conversation_history = self.pet_conversation_history[-12:]

        return PetResponse(
            text=response_text,
            emotion=self.emotion_engine.state.primary_emotion,
        )

    def _get_updated_system_prompt_for_pet(
        self, other_pet_name: str, relationship_description: str
    ) -> str:
        """Build system prompt for pet-to-pet conversation."""
        base_prompt = self._get_updated_prompt()
        pet_context = (
            f"\n\n当前场景：你正在和{other_pet_name}聊天。"
            f"你们的关系：{relationship_description}\n"
            f"话题：{self.personality_engine.personality.values[0] if self.personality_engine.personality.values else '日常'}\n"
            f"注意：像真实对话一样和{other_pet_name}交流，保持你的性格特点。回复要简短（1-2句话）。"
        )
        return base_prompt + pet_context

    def handle_action(self, action: str) -> Optional[PetResponse]:
        """Handle a user action (pet, feed, play) without LLM call."""
        # Apply emotion trigger
        trigger_map = {
            "pet": "user_pet",
            "feed": "user_feed",
            "play": "user_play",
        }
        trigger = trigger_map.get(action)
        if trigger:
            self.emotion_engine.apply_trigger(trigger)
        self.drives.tick()
        self.drives.apply_action(action)

        # Get personality-based reaction
        reaction = self.personality_engine.get_reaction_to_action(action)
        if reaction:
            return PetResponse(
                text=reaction,
                emotion=self.emotion_engine.state.primary_emotion,
                action=action,
            )
        return None

    def maybe_generate_proactive_message(
        self, now: Optional[float] = None
    ) -> Optional[PetResponse]:
        """Return a low-frequency drive-based nudge, or stay silent."""
        current_time = time.time() if now is None else now
        self.drives.tick(current_time)
        if current_time - self._last_proactive_at < settings.PROACTIVE_COOLDOWN:
            return None

        impulse = self.drives.strongest_impulse(
            threshold=settings.PROACTIVE_IMPULSE_THRESHOLD
        )
        if not impulse:
            return None

        templates = {
            "connection": f"{self.name}想看看你。忙完了记得来陪我一会儿。",
            "novelty": f"{self.name}有点无聊。今天有没有什么新鲜事？",
            "expression": f"{self.name}刚刚想到你了。你现在还好吗？",
            "safety": f"{self.name}想确认一下，你今天过得还顺利吗？",
            "play": f"{self.name}想玩一会儿。休息一下再继续忙吧。",
        }
        text = templates[impulse.drive_id]
        self.drives.relieve(impulse.drive_id, 0.55)
        self._last_proactive_at = current_time
        self.memory.save_message(
            self.pet_id,
            "pet",
            text,
            self.emotion_engine.state.primary_emotion,
        )
        return PetResponse(
            text=text,
            emotion=self.emotion_engine.state.primary_emotion,
            action="proactive",
        )

    def _capture_foresight(self, user_text: str):
        candidate = extract_foresight_candidate(user_text)
        if candidate:
            self.memory.store.save_foresight(self.pet_id, **candidate)

    def _update_emotion_from_response(self, response: str, user_text: str):
        """Heuristic emotion update based on conversation content."""
        # Simple keyword-based sentiment for MVP
        positive_words = ["喜欢", "开心", "好玩", "谢谢", "太好了", "棒", "爱"]
        negative_words = ["讨厌", "不好", "无聊", "哼", "烦", "走开"]

        user_positive = sum(1 for w in positive_words if w in user_text)
        user_negative = sum(1 for w in negative_words if w in user_text)

        if user_positive > user_negative:
            self.emotion_engine.apply_trigger("good_conversation")
        elif user_negative > user_positive:
            # Tsundere cat doesn't get sad from negative words, gets annoyed
            if self.personality_engine.traits.agreeableness < 0.5:
                self.emotion_engine.apply_custom(valence=-0.03, arousal=+0.05)
            else:
                self.emotion_engine.apply_trigger("bad_conversation")

    def _build_interaction_summary(self) -> dict:
        """Build a summary of recent interactions for personality evolution.

        Analyzes the last several user messages to produce a summary dict
        that guides trait drift in PersonalityEngine.update_traits().
        """
        # Get recent user messages from conversation history
        recent = self.conversation_history[-(self.max_history):]
        user_msgs = [m for m in recent if m.get("role") == "user"]

        # Simple keyword-based sentiment analysis
        positive_words = ["喜欢", "开心", "好玩", "谢谢", "太好了", "棒", "爱", "好棒", "真乖"]
        negative_words = ["讨厌", "不好", "无聊", "哼", "烦", "走开", "笨蛋", "坏"]

        all_user_text = " ".join(m.get("content", "") for m in user_msgs)
        pos_count = sum(1 for w in positive_words if w in all_user_text)
        neg_count = sum(1 for w in negative_words if w in all_user_text)

        if pos_count > neg_count:
            sentiment = "positive"
        elif neg_count > pos_count:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        # Detect new topics: user messages containing questions
        has_new_topics = "?" in all_user_text or "？" in all_user_text or "什么" in all_user_text

        # Detect routine: very short interactions
        is_routine = len(user_msgs) <= 2 and not has_new_topics

        return {
            "conversation_count": len(user_msgs),
            "sentiment": sentiment,
            "new_topics": has_new_topics,
            "routine": is_routine,
        }

    async def _extract_episode(self):
        """Extract an episode summary using LLM-driven extraction."""
        # Get recent messages (last ~3 turns)
        recent_messages = self.memory.get_recent_messages(self.pet_id, limit=8)
        if len(recent_messages) < 2:
            return

        # Convert to LLM message format
        llm_messages = []
        for msg in recent_messages:
            role = "user" if msg.get("sender") == "user" else "assistant"
            llm_messages.append({"role": role, "content": msg.get("text", "")})

        # Use extraction pipeline for LLM-driven summarization
        try:
            result = await self.extraction.summarize_episode(self.pet_id, llm_messages)
            summary = result.get("summary", "")
            importance = result.get("importance", 0.5)
            topics = result.get("topics", [])
            emotion_snap = result.get("emotion_snapshot", {})

            if not summary or summary == "（对话内容为空）":
                return

            # Save episode
            episode_id = self.memory.episodic.save_episode(
                pet_id=self.pet_id,
                summary=summary,
                participants=["user", self.pet_id],
                emotion_snapshot=emotion_snap or self.emotion_engine.state.to_dict(),
                importance=importance,
                turn_count=len([m for m in recent_messages if m.get("sender") == "user"]),
            )

            # Also embed and store in vector store
            from llm.embedding_client import get_embedding_client
            embedder = get_embedding_client()
            embedding = embedder.embed(summary)

            metadata = {
                "pet_id": self.pet_id,
                "importance": str(importance),
                "timestamp": str(__import__("time").time()),
                "topics": ",".join(topics) if topics else "",
            }
            self.memory.vector_store.add_episode(episode_id, summary, embedding, metadata)

            logger.info(
                f"Extracted episode for {self.pet_id}: {summary[:60]} "
                f"(importance={importance:.2f})"
            )

        except Exception as e:
            logger.warning(f"LLM episode extraction failed, using fallback: {e}")
            # Fallback to heuristic extraction
            await self._fallback_extract_episode(recent_messages)

    async def _extract_facts(self):
        """Extract facts from recent conversation using LLM."""
        recent_messages = self.memory.get_recent_messages(self.pet_id, limit=16)
        if len(recent_messages) < 4:
            return

        # Convert to LLM message format
        llm_messages = []
        for msg in recent_messages:
            role = "user" if msg.get("sender") == "user" else "assistant"
            llm_messages.append({"role": role, "content": msg.get("text", "")})

        try:
            facts = await self.extraction.extract_facts(self.pet_id, llm_messages)
            if facts:
                logger.info(f"Extracted {len(facts)} facts for {self.pet_id}")

                # Update user profile from extracted facts
                self._update_profile_from_facts(facts)

        except Exception as e:
            logger.warning(f"Fact extraction failed: {e}")

    def _update_profile_from_facts(self, facts: list[dict]):
        """Update user profile based on extracted facts."""
        patch = {"add": {}, "update": {}}

        interests = []
        preferences = []
        personality_notes = []

        for f in facts:
            category = f.get("category", "general")
            fact_text = f.get("fact", "")
            confidence = f.get("confidence", 0.5)

            if confidence < 0.6:
                continue

            if category == "interests":
                interests.append(fact_text)
            elif category == "preferences":
                preferences.append(fact_text)
            elif category == "personality":
                personality_notes.append(fact_text)
            elif category == "habits":
                preferences.append(fact_text)

        if interests:
            patch["add"]["interests"] = interests
        if preferences:
            patch["add"]["preferences"] = preferences
        if personality_notes:
            patch["add"]["personality_insights"] = personality_notes

        if patch["add"] or patch["update"]:
            self.memory.update_user_profile(self.pet_id, patch, reason="fact_extraction")

    async def _fallback_extract_episode(self, recent_messages: list[dict]):
        """Fallback heuristic episode extraction when LLM is unavailable."""
        user_msgs = [m for m in recent_messages if m.get("sender") == "user"]
        pet_msgs = [m for m in recent_messages if m.get("sender") == "pet"]

        if not user_msgs:
            return

        summary = f"和主人聊了{len(user_msgs)}轮对话"

        # Calculate importance based on keywords
        all_text = " ".join([m.get("text", "") for m in recent_messages])
        importance = 0.5
        important_keywords = ["喜欢", "讨厌", "名字", "工作", "学习", "梦想", "秘密"]
        for kw in important_keywords:
            if kw in all_text:
                importance += 0.1
        importance = min(1.0, importance)

        self.memory.episodic.save_episode(
            pet_id=self.pet_id,
            summary=summary,
            participants=["user", self.pet_id],
            emotion_snapshot=self.emotion_engine.state.to_dict(),
            importance=importance,
            turn_count=len(user_msgs),
        )

        logger.info(f"Fallback episode for {self.pet_id}: {summary} (importance={importance:.2f})")

    def clear_pet_conversation_history(self):
        """Clear inter-pet conversation history after a conversation ends."""
        self.pet_conversation_history.clear()
