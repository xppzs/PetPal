"""
Orchestrator - Multi-agent conversation manager.

The core innovation of PetPal: manages when and how pets
talk to each other autonomously.

Responsibilities:
- Periodically check if pets should start a conversation
- Select conversation topics based on shared context
- Manage turn order and conversation flow
- Update relationships after conversations
- Broadcast events to the frontend
"""

from __future__ import annotations

import asyncio
import logging
import random
import time
from typing import Callable, Awaitable, Optional

from agents.pet_agent import PetAgent
from agents.personality_engine import AgentState
from config import settings
from memory.sqlite_store import get_store

logger = logging.getLogger("petpal.orchestrator")

# Broadcast function type
BroadcastFn = Callable[[dict], Awaitable[None]]


class Orchestrator:
    """Manages autonomous pet-to-pet conversations."""

    def __init__(
        self,
        agents: dict[str, PetAgent],
        broadcast_fn: BroadcastFn,
    ):
        self.agents = agents
        self.broadcast = broadcast_fn
        self.store = get_store()

        # Relationship tracking: (pet_id_1, pet_id_2) -> {friendship, rivalry}
        # In-memory cache; DB is source of truth.
        self.relationships: dict[tuple[str, str], dict] = {}
        self._init_relationships()

        # Conversation state
        self.is_conversation_active = False
        self.last_conversation_time = 0.0

        # Background task
        self._task: Optional[asyncio.Task] = None
        self._proactive_task: Optional[asyncio.Task] = None
        self._manual_tasks: set[asyncio.Task] = set()
        self._running = False

    def _init_relationships(self):
        """Initialize relationships from DB, with defaults for new pairs."""
        pet_ids = list(self.agents.keys())
        for i, id1 in enumerate(pet_ids):
            for id2 in pet_ids[i + 1:]:
                key = tuple(sorted([id1, id2]))
                # Load from DB (returns defaults for non-existent pairs)
                rel = self.store.get_relationship(key[0], key[1])
                self.relationships[key] = rel

    def get_relationship(self, pet_id_1: str, pet_id_2: str) -> dict:
        """Get the relationship between two pets."""
        key = tuple(sorted([pet_id_1, pet_id_2]))
        return self.relationships.get(key, {
            "friendship": 50.0,
            "rivalry": 10.0,
            "total_interactions": 0,
            "last_interaction_at": 0.0,
        })

    def get_relationship_description(self, pet_id_1: str, pet_id_2: str) -> str:
        """Get a natural language description of the relationship."""
        rel = self.get_relationship(pet_id_1, pet_id_2)
        friendship = rel["friendship"]
        rivalry = rel["rivalry"]

        if friendship > 80:
            desc = "非常要好的朋友，互相信任"
        elif friendship > 60:
            desc = "关系不错的朋友"
        elif friendship > 40:
            desc = "普通 acquaintances，还算合得来"
        elif rivalry > 60:
            desc = "关系紧张，经常互相看不顺眼"
        elif rivalry > 40:
            desc = "有些小摩擦，但不至于太严重"
        else:
            desc = "还在互相了解中"

        return desc

    def start(self):
        """Start the orchestrator background task."""
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run_loop())
        self._proactive_task = asyncio.create_task(self._run_proactive_loop())
        logger.info("Orchestrator started")

    def stop(self):
        """Stop the orchestrator."""
        self._running = False
        if self._task:
            self._task.cancel()
        if self._proactive_task:
            self._proactive_task.cancel()
        for task in self._manual_tasks:
            task.cancel()
        self._manual_tasks.clear()
        logger.info("Orchestrator stopped")

    def request_conversation(self, topic: Optional[str] = None):
        """Run a user-requested conversation under orchestrator ownership."""
        task = asyncio.create_task(self.trigger_conversation(topic))
        self._manual_tasks.add(task)
        task.add_done_callback(self._manual_tasks.discard)

    async def _run_loop(self):
        """Main loop: periodically check if pets should talk."""
        while self._running:
            try:
                await asyncio.sleep(settings.CONVERSATION_CHECK_INTERVAL)

                if self.is_conversation_active:
                    continue

                # Check if enough time has passed since last conversation
                elapsed = time.time() - self.last_conversation_time
                if elapsed < settings.MIN_CONVERSATION_DELAY:
                    continue

                # Check if any pets are idle and available
                available_pets = [
                    agent for agent in self.agents.values()
                    if agent.personality_engine.can_interact()
                ]

                if len(available_pets) < 2:
                    continue

                # Check if any pet wants to initiate
                for pet in available_pets:
                    if pet.personality_engine.should_initiate_conversation():
                        # Pick a conversation partner
                        partners = [p for p in available_pets if p.pet_id != pet.pet_id]
                        if partners:
                            partner = random.choice(partners)
                            await self._run_conversation(pet, partner)
                            break

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Orchestrator error: {e}", exc_info=True)
                await asyncio.sleep(10)

    async def _run_proactive_loop(self):
        """Periodically let idle pets reply when an internal drive is strong."""
        while self._running:
            try:
                await asyncio.sleep(settings.PROACTIVE_CHECK_INTERVAL)
                if self.is_conversation_active:
                    continue

                for agent in self.agents.values():
                    if not agent.personality_engine.can_interact():
                        continue
                    response = agent.maybe_generate_proactive_message()
                    if not response:
                        continue
                    await self.broadcast({
                        "type": "pet_reply",
                        "petId": agent.pet_id,
                        "text": response.text,
                        "emotion": response.emotion,
                        "proactive": True,
                    })
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Proactive loop error: {e}", exc_info=True)
                await asyncio.sleep(10)

    async def trigger_conversation(self, topic: Optional[str] = None):
        """Manually trigger a pet conversation (from user request)."""
        if self.is_conversation_active:
            logger.info("Conversation already active, skipping")
            return

        available_pets = [
            agent for agent in self.agents.values()
            if agent.personality_engine.can_interact()
        ]

        if len(available_pets) < 2:
            logger.info("Not enough available pets for conversation")
            return

        # Pick two random pets
        pet1 = random.choice(available_pets)
        partners = [p for p in available_pets if p.pet_id != pet1.pet_id]
        pet2 = random.choice(partners)

        await self._run_conversation(pet1, pet2, topic)

    async def _run_conversation(
        self,
        initiator: PetAgent,
        responder: PetAgent,
        topic: Optional[str] = None,
    ):
        """Run a full pet-to-pet conversation."""
        self.is_conversation_active = True
        self.last_conversation_time = time.time()

        # Select topic if not provided
        if not topic:
            topic = self._select_topic(initiator, responder)

        rel_desc = self.get_relationship_description(initiator.pet_id, responder.pet_id)
        max_turns = random.randint(3, settings.MAX_CONVERSATION_TURNS)

        logger.info(
            f"Starting conversation: {initiator.name} <-> {responder.name}, "
            f"topic: {topic}, max_turns: {max_turns}"
        )

        # Broadcast start
        await self.broadcast({
            "type": "pet_conversation_start",
            "participants": [initiator.pet_id, responder.pet_id],
            "topic": topic,
        })

        try:
            # Set both pets to INTERACTING_PET state
            initiator.personality_engine.transition(AgentState.INTERACTING_PET)
            responder.personality_engine.transition(AgentState.INTERACTING_PET)

            # Initiator starts the conversation
            init_response = await initiator.respond_to_pet(
                other_pet_name=responder.name,
                other_pet_text=f"(开始一个新话题)",
                conversation_context=topic,
                relationship_description=rel_desc,
            )

            await self.broadcast({
                "type": "pet_conversation_turn",
                "from": initiator.pet_id,
                "to": responder.pet_id,
                "text": init_response.text,
                "emotion": init_response.emotion,
            })

            # Turn loop
            current_speaker = responder
            current_listener = initiator
            last_text = init_response.text
            conversation_sentiment = 0.0  # Positive = friendly, negative = argumentative

            for turn in range(max_turns - 1):
                await asyncio.sleep(settings.TURN_DELAY)

                response = await current_speaker.respond_to_pet(
                    other_pet_name=current_listener.name,
                    other_pet_text=last_text,
                    conversation_context=topic,
                    relationship_description=rel_desc,
                )

                await self.broadcast({
                    "type": "pet_conversation_turn",
                    "from": current_speaker.pet_id,
                    "to": current_listener.pet_id,
                    "text": response.text,
                    "emotion": response.emotion,
                })

                # Simple sentiment tracking
                positive_words = ["哈", "嗯", "好的", "对", "喜欢", "开心", "有趣"]
                negative_words = ["哼", "讨厌", "不要", "笨", "才不", "无聊"]
                pos = sum(1 for w in positive_words if w in response.text)
                neg = sum(1 for w in negative_words if w in response.text)
                conversation_sentiment += (pos - neg) * 0.5

                last_text = response.text

                # Swap speakers
                current_speaker, current_listener = current_listener, current_speaker

                # Early exit if energy is low
                if current_speaker.emotion_engine.state.energy < 0.15:
                    logger.info(f"{current_speaker.name} is too tired, ending conversation")
                    break

            # Broadcast end
            summary = f"{initiator.name}和{responder.name}聊了关于{topic}的话题"
            await self.broadcast({
                "type": "pet_conversation_end",
                "summary": summary,
            })

            # Update relationship based on conversation sentiment
            self._update_relationship(
                initiator.pet_id,
                responder.pet_id,
                conversation_sentiment,
            )

            # Clear pet conversation histories
            initiator.clear_pet_conversation_history()
            responder.clear_pet_conversation_history()

            # Return to idle
            initiator.personality_engine.transition(AgentState.IDLE)
            responder.personality_engine.transition(AgentState.IDLE)

        except Exception as e:
            logger.error(f"Conversation error: {e}", exc_info=True)
            # Ensure pets return to idle state
            initiator.personality_engine.transition(AgentState.IDLE)
            responder.personality_engine.transition(AgentState.IDLE)
        finally:
            self.is_conversation_active = False

    def _select_topic(self, initiator: PetAgent, responder: PetAgent) -> str:
        """Select a conversation topic based on personalities and context."""
        topics = [
            # Shared observations
            "主人今天在做什么",
            "今天天气怎么样",
            "最近吃到了什么好吃的",
            # Personality-driven
            "最喜欢的玩具",
            "窗外看到的东西",
            "睡觉的舒适位置",
            "主人最近的变化",
            # Fun topics
            "如果能出去冒险想去哪里",
            "最喜欢的零食",
            "对方的一个有趣习惯",
        ]

        # Weight by personality
        weights = []
        for topic in topics:
            w = 1.0
            # Extraverted pets prefer social topics
            if "主人" in topic or "对方" in topic:
                w += initiator.personality_engine.traits.extraversion * 0.5
            # Open pets prefer imaginative topics
            if "冒险" in topic or "如果" in topic:
                w += initiator.personality_engine.traits.openness * 0.5
            weights.append(w)

        return random.choices(topics, weights=weights, k=1)[0]

    def _update_relationship(
        self,
        pet_id_1: str,
        pet_id_2: str,
        sentiment: float,
    ):
        """Update the relationship between two pets after a conversation.

        Persists to SQLite (source of truth) and refreshes the in-memory cache.
        """
        key = tuple(sorted([pet_id_1, pet_id_2]))

        # Compute deltas from conversation sentiment
        if sentiment > 0:
            friendship_delta = sentiment * 2
            rivalry_delta = -sentiment * 0.5
        elif sentiment < 0:
            friendship_delta = sentiment * 0.5  # negative
            rivalry_delta = abs(sentiment) * 2
        else:
            friendship_delta = 0
            rivalry_delta = 0

        # Persist to DB (source of truth)
        self.store.update_relationship(
            key[0], key[1],
            friendship_delta=friendship_delta,
            rivalry_delta=rivalry_delta,
            sentiment_entry={
                "sentiment": round(sentiment, 4),
                "timestamp": time.time(),
            },
        )

        # Refresh cache from DB
        self.relationships[key] = self.store.get_relationship(key[0], key[1])

        logger.info(
            f"Relationship updated: {pet_id_1} <-> {pet_id_2}, "
            f"friendship={self.relationships[key]['friendship']:.1f}, "
            f"rivalry={self.relationships[key]['rivalry']:.1f}"
        )
