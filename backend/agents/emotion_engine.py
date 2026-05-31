"""
Emotion Engine - Manages the pet's emotional state.

Implements a 5-dimensional PAD+TE emotion model:
- Valence: sad (-1) to happy (+1)
- Arousal: calm (0) to excited (1)
- Dominance: submissive (0) to dominant (1)
- Trust: distrustful (0) to trustful (1)
- Energy: tired (0) to energetic (1)

Emotions decay toward baseline over time.
"""

from __future__ import annotations

import time
from typing import Optional

from models.emotion import EmotionState


# Emotion trigger definitions
EMOTION_TRIGGERS = {
    "user_praise":    {"valence": +0.15, "trust": +0.10},
    "user_ignore":    {"valence": -0.02},
    "user_play":      {"valence": +0.10, "arousal": +0.20, "energy": -0.10},
    "user_pet":       {"valence": +0.08, "trust": +0.05},
    "user_feed":      {"valence": +0.10, "trust": +0.10, "energy": +0.15},
    "pet_mean":       {"valence": -0.05, "trust": -0.05},
    "pet_friendly":   {"valence": +0.05, "trust": +0.03},
    "pet_argument":   {"valence": -0.10, "arousal": +0.15, "trust": -0.08},
    "good_conversation": {"valence": +0.08, "trust": +0.05},
    "bad_conversation":  {"valence": -0.06, "trust": -0.03},
}


class EmotionEngine:
    """Manages emotional state with decay, triggers, and baseline drift."""

    def __init__(
        self,
        baseline: Optional[dict] = None,
        decay_rate: float = 0.02,
    ):
        self.state = EmotionState(
            valence=baseline.get("valence", 0.5) if baseline else 0.5,
            arousal=baseline.get("arousal", 0.3) if baseline else 0.3,
            dominance=baseline.get("dominance", 0.5) if baseline else 0.5,
            trust=baseline.get("trust", 0.5) if baseline else 0.5,
            energy=baseline.get("energy", 0.5) if baseline else 0.5,
        )
        self.state.update()

        self.baseline = baseline or {
            "valence": 0.5,
            "arousal": 0.3,
            "dominance": 0.5,
            "trust": 0.5,
            "energy": 0.5,
        }
        self.decay_rate = decay_rate
        self.last_tick = time.time()

    def tick(self):
        """Apply emotion decay toward baseline. Called periodically."""
        now = time.time()
        elapsed = now - self.last_tick
        self.last_tick = now

        # Number of decay steps (each step = 10 seconds)
        steps = elapsed / 10.0
        if steps < 0.01:
            return

        decay = self.decay_rate * steps

        # Drift toward baseline
        for dim in ["valence", "arousal", "dominance", "trust", "energy"]:
            current = getattr(self.state, dim)
            target = self.baseline.get(dim, 0.5)
            distance = target - current
            setattr(self.state, dim, current + distance * decay)

        self.state.update()

    def apply_trigger(self, trigger_name: str, intensity: float = 1.0):
        """Apply an emotion trigger (e.g., 'user_praise', 'pet_mean')."""
        trigger = EMOTION_TRIGGERS.get(trigger_name)
        if not trigger:
            return

        for dim, delta in trigger.items():
            if hasattr(self.state, dim):
                current = getattr(self.state, dim)
                setattr(self.state, dim, current + delta * intensity)

        self.state.update()

    def apply_custom(self, **kwargs):
        """Apply custom emotion changes. E.g., apply_custom(valence=0.1, arousal=-0.05)."""
        for dim, delta in kwargs.items():
            if hasattr(self.state, dim):
                current = getattr(self.state, dim)
                setattr(self.state, dim, current + delta)

        self.state.update()

    def get_state_dict(self) -> dict:
        """Get the current emotion state as a dictionary for JSON serialization."""
        return self.state.to_dict()

    def get_prompt_context(self) -> str:
        """Get a natural language description of current emotion for LLM prompts."""
        s = self.state
        parts = []

        # Primary mood
        if s.valence > 0.3:
            parts.append("心情不错")
        elif s.valence < -0.3:
            parts.append("心情不好")

        # Arousal
        if s.arousal > 0.6:
            parts.append("很兴奋")
        elif s.arousal < 0.2:
            parts.append("很平静")

        # Trust
        if s.trust > 0.7:
            parts.append("很信任对方")
        elif s.trust < 0.3:
            parts.append("有些防备")

        # Energy
        if s.energy < 0.2:
            parts.append("有点累了")
        elif s.energy > 0.8:
            parts.append("精力充沛")

        emotion = s.primary_emotion
        emotion_cn = {
            "happy": "开心", "excited": "兴奋", "content": "满足",
            "sad": "难过", "angry": "生气", "anxious": "焦虑",
            "sleepy": "困倦", "bored": "无聊", "neutral": "平静",
        }.get(emotion, "平静")

        mood_str = "、".join(parts) if parts else "状态平稳"
        return f"当前情绪：{emotion_cn}（{mood_str}）"
