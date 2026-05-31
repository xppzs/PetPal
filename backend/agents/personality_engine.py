"""
Personality Engine - State machine and behavioral traits for pets.

Manages the agent state transitions:
  IDLE -> OBSERVING -> INTERACTING_USER / INTERACTING_PET -> THINKING -> IDLE

Also provides personality-aware behavior modifiers and trait evolution.
"""

from __future__ import annotations

import enum
import json
import logging
import time
from pathlib import Path
import random as _random
from typing import Optional

from models.pet import PetPersonality

logger = logging.getLogger("petpal.personality")


class AgentState(enum.Enum):
    IDLE = "idle"
    OBSERVING = "observing"
    INTERACTING_USER = "interacting_user"
    INTERACTING_PET = "interacting_pet"
    THINKING = "thinking"


class PersonalityEngine:
    """Manages agent state machine and personality-driven behavior."""

    def __init__(self, personality: PetPersonality, pet_data_path: Optional[str] = None):
        self.personality = personality
        self.state = AgentState.IDLE
        self.conversation_count = 0
        self.total_interactions = 0
        self.pet_data_path = pet_data_path

    @property
    def traits(self):
        return self.personality.traits

    def transition(self, new_state: AgentState):
        """Transition to a new agent state."""
        self.state = new_state

        if new_state == AgentState.INTERACTING_USER:
            self.total_interactions += 1

    def can_interact(self) -> bool:
        """Check if the pet is available for interaction."""
        return self.state in (AgentState.IDLE, AgentState.OBSERVING)

    def update_traits(self, interaction_summary: dict):
        """Update personality traits based on interaction summary.

        Trait drift is very slow (max 0.01 per call) to prevent rapid
        personality changes. All traits are clamped to [0.0, 1.0].

        Args:
            interaction_summary: dict with keys:
                - conversation_count (int): number of user turns
                - sentiment (str): "positive", "negative", or "neutral"
                - new_topics (bool): whether new topics were introduced
                - routine (bool): whether the interaction was routine
        """
        t = self.traits

        # High interaction volume → more extraverted (max +0.01)
        if interaction_summary.get("conversation_count", 0) > 5:
            t.extraversion = min(1.0, t.extraversion + 0.01)

        # Positive conversations → more agreeable (max +0.005)
        if interaction_summary.get("sentiment") == "positive":
            t.agreeableness = min(1.0, t.agreeableness + 0.005)

        # Negative/stressful conversations → more neurotic (max +0.005)
        if interaction_summary.get("sentiment") == "negative":
            t.neuroticism = min(1.0, t.neuroticism + 0.005)

        # New topics/questions → more open (max +0.005)
        if interaction_summary.get("new_topics", False):
            t.openness = min(1.0, t.openness + 0.005)

        # Consistent routines → more conscientious (max +0.005)
        if interaction_summary.get("routine", False):
            t.conscientiousness = min(1.0, t.conscientiousness + 0.005)

        logger.info(
            f"Traits updated for pet: O={t.openness:.3f} C={t.conscientiousness:.3f} "
            f"E={t.extraversion:.3f} A={t.agreeableness:.3f} N={t.neuroticism:.3f}"
        )

    def save_traits(self, pet_data_path: Optional[str] = None):
        """Save current traits to the pet character JSON file.

        Args:
            pet_data_path: Path to the pet JSON file. Falls back to
                           self.pet_data_path if not provided.
        """
        path_str = pet_data_path or self.pet_data_path
        if not path_str:
            logger.warning("Cannot save traits: no pet_data_path configured")
            return

        path = Path(path_str)
        if not path.exists():
            logger.warning(f"Pet data file not found: {path}")
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            data.setdefault("personality", {})["traits"] = {
                "openness": self.traits.openness,
                "conscientiousness": self.traits.conscientiousness,
                "extraversion": self.traits.extraversion,
                "agreeableness": self.traits.agreeableness,
                "neuroticism": self.traits.neuroticism,
            }

            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.info(f"Traits saved to {path}")
        except Exception as e:
            logger.error(f"Failed to save traits to {path}: {e}")

    def load_traits(self, pet_data_path: Optional[str] = None):
        """Load traits from the pet character JSON file into memory.

        Args:
            pet_data_path: Path to the pet JSON file. Falls back to
                           self.pet_data_path if not provided.
        """
        path_str = pet_data_path or self.pet_data_path
        if not path_str:
            logger.warning("Cannot load traits: no pet_data_path configured")
            return

        path = Path(path_str)
        if not path.exists():
            logger.warning(f"Pet data file not found: {path}")
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            traits_data = data.get("personality", {}).get("traits", {})
            self.traits.openness = traits_data.get("openness", self.traits.openness)
            self.traits.conscientiousness = traits_data.get("conscientiousness", self.traits.conscientiousness)
            self.traits.extraversion = traits_data.get("extraversion", self.traits.extraversion)
            self.traits.agreeableness = traits_data.get("agreeableness", self.traits.agreeableness)
            self.traits.neuroticism = traits_data.get("neuroticism", self.traits.neuroticism)

            logger.info(f"Traits loaded from {path}")
        except Exception as e:
            logger.error(f"Failed to load traits from {path}: {e}")

    def should_initiate_conversation(self) -> bool:
        """
        Determine if this pet should try to initiate a conversation.
        Higher extraversion = more likely to initiate.
        """
        if not self.can_interact():
            return False

        # Base probability from extraversion
        base_prob = self.traits.extraversion * 0.3

        # Increase if hasn't talked in a while
        idle_bonus = min(0.2, self.conversation_count * 0.01)

        return _random.random() < (base_prob + idle_bonus)

    def get_response_style(self) -> str:
        """
        Get personality-driven response style instructions for the LLM.
        """
        traits = self.traits
        styles = []

        # Extraversion affects verbosity
        if traits.extraversion > 0.7:
            styles.append("说话活泼热情，喜欢用感叹号")
        elif traits.extraversion < 0.3:
            styles.append("说话简短内敛，不爱多话")

        # Agreeableness affects tone
        if traits.agreeableness > 0.7:
            styles.append("语气温和友善，关心对方")
        elif traits.agreeableness < 0.3:
            styles.append("说话直率甚至有些毒舌")

        # Neuroticism affects emotional expression
        if traits.neuroticism > 0.7:
            styles.append("情绪波动大，容易敏感")
        elif traits.neuroticism < 0.3:
            styles.append("情绪稳定，不容易表露感情")

        # Openness affects creativity
        if traits.openness > 0.7:
            styles.append("喜欢用比喻和有趣的表达")
        elif traits.openness < 0.3:
            styles.append("说话朴实直接，不喜欢花哨")

        # Conscientiousness affects thoughtfulness
        if traits.conscientiousness > 0.7:
            styles.append("回答有条理，考虑周全")
        elif traits.conscientiousness < 0.3:
            styles.append("随性随意，不太在意细节")

        return "；".join(styles) if styles else "说话风格自然平和"

    def get_reaction_to_action(self, action: str) -> Optional[str]:
        """Get a personality-based reaction to a user action."""
        reactions = {
            "pet": {
                "high_agreeableness": [
                    "（舒服地眯起眼睛）",
                    "（蹭了蹭你的手）",
                ],
                "low_agreeableness": [
                    "（假装不在意，但没有躲开）",
                    "（微微侧头，斜了你一眼）",
                ],
            },
            "feed": {
                "high_agreeableness": [
                    "（开心地吃起来）",
                    "（眼睛亮了起来）",
                ],
                "low_agreeableness": [
                    "（先闻了闻，然后才开始吃）",
                    "（虽然嘴上不说，但吃得很开心）",
                ],
            },
            "play": {
                "high_extraversion": [
                    "（兴奋地跳了起来）",
                    "（迫不及待地冲过来）",
                ],
                "low_extraversion": [
                    "（犹豫了一下，然后慢慢靠近）",
                    "（看起来有点兴趣）",
                ],
            },
        }

        action_reactions = reactions.get(action, {})
        if not action_reactions:
            return None

        # Choose based on relevant trait
        if action == "pet" or action == "feed":
            key = "high_agreeableness" if self.traits.agreeableness > 0.5 else "low_agreeableness"
        else:
            key = "high_extraversion" if self.traits.extraversion > 0.5 else "low_extraversion"

        options = action_reactions.get(key, [])
        return _random.choice(options) if options else None
