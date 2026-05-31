"""PetPal Backend Configuration."""

import os
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class Settings:
    # DashScope (Qwen) API
    DASHSCOPE_API_KEY: str = field(
        default_factory=lambda: os.getenv("DASHSCOPE_API_KEY", "")
    )
    DASHSCOPE_MODEL: str = field(
        default_factory=lambda: os.getenv("DASHSCOPE_MODEL", "qwen3.6-plus")
    )
    DASHSCOPE_BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    # Backend
    BACKEND_HOST: str = field(
        default_factory=lambda: os.getenv("BACKEND_HOST", "127.0.0.1")
    )
    BACKEND_PORT: int = field(
        default_factory=lambda: int(os.getenv("BACKEND_PORT", "8765"))
    )

    # Paths
    DATA_DIR: Path = field(default_factory=lambda: Path(__file__).parent / "data")
    PETS_DIR: Path = field(default_factory=lambda: Path(__file__).parent / "data" / "pets")

    # LLM
    MAX_TOKENS: int = 512
    TEMPERATURE: float = 0.8
    SYSTEM_PROMPT_MAX_LENGTH: int = 2000

    # Emotion
    EMOTION_DECAY_RATE: float = 0.02  # Per tick
    EMOTION_TICK_INTERVAL: float = 10.0  # Seconds

    # Orchestrator
    CONVERSATION_CHECK_INTERVAL: float = 120.0  # Seconds between conversation trigger checks
    MIN_CONVERSATION_DELAY: float = 60.0  # Minimum seconds between pet conversations
    MAX_CONVERSATION_TURNS: int = 6
    TURN_DELAY: float = 2.0  # Seconds between turns in pet conversation

    # Proactive drive heartbeat
    PROACTIVE_CHECK_INTERVAL: float = 60.0
    PROACTIVE_COOLDOWN: float = 1800.0
    PROACTIVE_IMPULSE_THRESHOLD: float = 0.8

    def validate(self) -> list[str]:
        """Return list of configuration warnings."""
        warnings = []
        if not self.DASHSCOPE_API_KEY:
            warnings.append("DASHSCOPE_API_KEY not set - LLM calls will fail")
        return warnings


# Singleton
settings = Settings()
