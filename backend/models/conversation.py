"""Conversation data models."""

from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Optional


class PetResponse(BaseModel):
    """A pet's response to a user message or action."""
    text: str
    emotion: str  # Primary emotion label
    action: Optional[str] = None  # Optional animation/action trigger


class ClientMessage(BaseModel):
    """Message from the frontend client."""
    type: str
    petId: Optional[str] = None
    text: Optional[str] = None
    action: Optional[str] = None
    topic: Optional[str] = None


class ConversationTurn(BaseModel):
    """A single turn in a conversation."""
    speaker_id: str
    text: str
    emotion: str
    timestamp: float


class PetConversation(BaseModel):
    """A conversation between two or more pets."""
    participants: list[str]
    topic: str
    turns: list[ConversationTurn] = Field(default_factory=list)
    started_at: float = 0.0
    ended_at: Optional[float] = None
    summary: Optional[str] = None

    def add_turn(self, speaker_id: str, text: str, emotion: str, timestamp: float):
        self.turns.append(ConversationTurn(
            speaker_id=speaker_id,
            text=text,
            emotion=emotion,
            timestamp=timestamp,
        ))
