"""Pet character data models."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class EmotionInit(BaseModel):
    """Initial emotion state (without primary_emotion)."""
    valence: float = 0.5
    arousal: float = 0.3
    dominance: float = 0.5
    trust: float = 0.5
    energy: float = 0.5


class PersonalityTraits(BaseModel):
    """Big Five personality traits (0-1 scale)."""
    openness: float = 0.5
    conscientiousness: float = 0.5
    extraversion: float = 0.5
    agreeableness: float = 0.5
    neuroticism: float = 0.5


class PetPersonality(BaseModel):
    """Full personality definition."""
    traits: PersonalityTraits
    values: list[str] = Field(default_factory=list)
    quirks: list[str] = Field(default_factory=list)
    likes: list[str] = Field(default_factory=list)
    dislikes: list[str] = Field(default_factory=list)


class PetAppearance(BaseModel):
    """Visual appearance configuration."""
    primary_color: str = "#FFFFFF"
    secondary_color: str = "#CCCCCC"
    accessories: list[str] = Field(default_factory=list)
    size: str = "medium"
    emoji: str = "🐾"


class PetVoice(BaseModel):
    """Voice/TTS configuration."""
    tts_provider: str = "edge_tts"
    voice_id: str = "zh-CN-XiaoxiaoNeural"
    pitch: float = 1.0
    speed: float = 1.0


class PetCharacter(BaseModel):
    """Complete pet character definition."""
    pet_id: str
    name: str
    animal_type: str
    personality_archetype: str
    appearance: PetAppearance
    personality: PetPersonality
    voice: PetVoice
    initial_emotion: EmotionInit
    source_path: Optional[str] = Field(default=None, exclude=True)

    @classmethod
    def load_from_file(cls, filepath: Path) -> PetCharacter:
        """Load a pet character from a JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(**data, source_path=str(filepath))

    @classmethod
    def load_defaults(cls) -> list[PetCharacter]:
        """Load all default pet characters from the data/pets directory."""
        pets_dir = Path(__file__).parent.parent / "data" / "pets"
        pets = []

        if not pets_dir.exists():
            return pets

        for filepath in sorted(pets_dir.glob("*.json")):
            try:
                pet = cls.load_from_file(filepath)
                pets.append(pet)
            except Exception as e:
                import logging
                logging.getLogger("petpal").warning(
                    f"Failed to load pet from {filepath}: {e}"
                )

        return pets
