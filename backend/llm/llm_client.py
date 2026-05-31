"""
LLM Client - Unified interface for DashScope (Qwen) API.

Uses the OpenAI-compatible API format provided by DashScope.
"""

from __future__ import annotations

import logging
from typing import Optional

from openai import AsyncOpenAI

from config import settings

logger = logging.getLogger("petpal.llm")


class LLMClient:
    """Async LLM client for DashScope Qwen API (OpenAI-compatible)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.model = model or settings.DASHSCOPE_MODEL
        self.client = AsyncOpenAI(
            api_key=api_key or settings.DASHSCOPE_API_KEY,
            base_url=base_url or settings.DASHSCOPE_BASE_URL,
        )

    async def chat(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: Optional[list[dict]] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Send a chat completion request.

        Args:
            system_prompt: The system instruction for the LLM
            user_message: The current user/trigger message
            conversation_history: Previous messages in the conversation
            temperature: Override default temperature
            max_tokens: Override default max tokens

        Returns:
            The assistant's response text
        """
        messages = [{"role": "system", "content": system_prompt}]

        # Add conversation history
        if conversation_history:
            messages.extend(conversation_history)

        # Add current message
        messages.append({"role": "user", "content": user_message})

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or settings.TEMPERATURE,
                max_tokens=max_tokens or settings.MAX_TOKENS,
            )
            text = response.choices[0].message.content or ""
            return text.strip()

        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            # Fallback response
            return "...（我好像走神了，你能再说一遍吗？）"

    async def chat_multi_turn(
        self,
        system_prompt: str,
        messages: list[dict],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Send a multi-turn conversation to the LLM.

        Args:
            system_prompt: System instruction
            messages: Full message history [{role, content}, ...]
            temperature: Override temperature
            max_tokens: Override max tokens

        Returns:
            The assistant's response text
        """
        full_messages = [
            {"role": "system", "content": system_prompt},
            *messages,
        ]

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                temperature=temperature or settings.TEMPERATURE,
                max_tokens=max_tokens or settings.MAX_TOKENS,
            )
            text = response.choices[0].message.content or ""
            return text.strip()

        except Exception as e:
            logger.error(f"LLM multi-turn call failed: {e}")
            return "...（我需要想一下...）"


# Singleton instance
llm_client = LLMClient()
