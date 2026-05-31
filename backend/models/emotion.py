"""Emotion state model."""

from __future__ import annotations

from pydantic import BaseModel


class EmotionState(BaseModel):
    """Current emotion state of a pet (PAD + Trust + Energy)."""
    valence: float = 0.0     # -1.0 (sad) to +1.0 (happy)
    arousal: float = 0.0     #  0.0 (calm) to 1.0 (excited)
    dominance: float = 0.5   #  0.0 (submissive) to 1.0 (dominant)
    trust: float = 0.5       #  0.0 (distrustful) to 1.0 (trustful)
    energy: float = 0.5      #  0.0 (tired) to 1.0 (energetic)
    primary_emotion: str = "neutral"

    def derive_primary_emotion(self) -> str:
        """Derive the primary emotion label from valence/arousal."""
        v = self.valence
        a = self.arousal

        if v > 0.3 and a > 0.5:
            return "excited"
        elif v > 0.3 and a <= 0.5:
            return "content"
        elif v > 0.1 and a > 0.3:
            return "happy"
        elif v < -0.3 and a > 0.5:
            return "angry"
        elif v < -0.3 and a <= 0.5:
            return "sad"
        elif v < -0.1 and a > 0.3:
            return "anxious"
        elif self.energy < 0.2:
            return "sleepy"
        elif a < 0.2:
            return "bored"
        else:
            return "neutral"

    def update(self):
        """Recalculate derived values."""
        self.primary_emotion = self.derive_primary_emotion()
        # Clamp values
        self.valence = max(-1.0, min(1.0, self.valence))
        self.arousal = max(0.0, min(1.0, self.arousal))
        self.dominance = max(0.0, min(1.0, self.dominance))
        self.trust = max(0.0, min(1.0, self.trust))
        self.energy = max(0.0, min(1.0, self.energy))

    def to_dict(self) -> dict:
        return {
            "valence": round(self.valence, 3),
            "arousal": round(self.arousal, 3),
            "dominance": round(self.dominance, 3),
            "trust": round(self.trust, 3),
            "energy": round(self.energy, 3),
            "primaryEmotion": self.primary_emotion,
        }
