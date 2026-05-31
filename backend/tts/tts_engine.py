"""
TTS Engine - Abstract TTS interface and caching engine.

Provides an abstract base class for TTS providers and a concrete TTSEngine
that wraps a provider with an audio cache layer.
"""

from __future__ import annotations

import hashlib
import logging
from abc import ABC, abstractmethod
from typing import Optional

logger = logging.getLogger("petpal.tts")


class TTSProvider(ABC):
    """Abstract base class for TTS providers."""

    @abstractmethod
    async def synthesize(
        self, text: str, voice_id: str, rate: str = "+0%", pitch: str = "+0Hz"
    ) -> bytes:
        """Synthesize text to audio bytes.

        Args:
            text: Text to synthesize.
            voice_id: Voice identifier (e.g., "zh-CN-XiaoxiaoNeural").
            rate: Speaking rate adjustment (e.g., "+0%", "-10%").
            pitch: Pitch adjustment (e.g., "+0Hz", "-20Hz").

        Returns:
            Audio bytes in MP3 format.

        Raises:
            RuntimeError: If the TTS provider is unavailable.
        """
        ...

    @abstractmethod
    async def get_available_voices(self, language: str = "zh") -> list[dict]:
        """Get list of available voices, optionally filtered by language.

        Args:
            language: Language code to filter by (e.g., "zh", "en").

        Returns:
            List of voice info dictionaries.

        Raises:
            RuntimeError: If the TTS provider is unavailable.
        """
        ...


class TTSEngine:
    """TTS engine with audio caching support.

    Wraps a TTSProvider and caches synthesized audio by content hash
    to avoid regenerating the same speech.
    """

    def __init__(self, provider: Optional[TTSProvider] = None):
        self._provider = provider
        self._cache: dict[str, bytes] = {}

    @property
    def provider(self) -> Optional[TTSProvider]:
        """Get the TTS provider, initializing the default if needed."""
        if self._provider is None:
            try:
                from tts.edge_tts_provider import EdgeTTSProvider

                self._provider = EdgeTTSProvider()
            except Exception as e:
                logger.warning(f"Failed to initialize EdgeTTSProvider: {e}")
                self._provider = None
        return self._provider

    def _make_cache_key(self, text: str, voice_id: str, rate: str, pitch: str) -> str:
        """Generate a cache key from synthesis parameters."""
        raw = f"{text}|{voice_id}|{rate}|{pitch}"
        return hashlib.md5(raw.encode("utf-8")).hexdigest()

    async def synthesize(
        self, text: str, voice_id: str, rate: str = "+0%", pitch: str = "+0Hz"
    ) -> bytes:
        """Synthesize text to audio bytes with caching.

        Args:
            text: Text to synthesize.
            voice_id: Voice identifier.
            rate: Speaking rate adjustment.
            pitch: Pitch adjustment.

        Returns:
            Audio bytes in MP3 format.

        Raises:
            RuntimeError: If no TTS provider is available.
        """
        if not self.provider:
            raise RuntimeError(
                "No TTS provider available. Install edge-tts: pip install edge-tts>=6.1.0"
            )

        cache_key = self._make_cache_key(text, voice_id, rate, pitch)
        cached = self._cache.get(cache_key)
        if cached is not None:
            logger.debug(f"TTS cache hit for key={cache_key[:8]}...")
            return cached

        logger.debug(f"TTS cache miss, synthesizing key={cache_key[:8]}...")
        audio_data = await self.provider.synthesize(text, voice_id, rate, pitch)
        self._cache[cache_key] = audio_data
        logger.info(
            f"Synthesized {len(audio_data)} bytes for text={text[:30]!r} "
            f"voice={voice_id}"
        )
        return audio_data

    async def get_available_voices(self, language: str = "zh") -> list[dict]:
        """Get available voices, optionally filtered by language."""
        if not self.provider:
            raise RuntimeError(
                "No TTS provider available. Install edge-tts: pip install edge-tts>=6.1.0"
            )
        return await self.provider.get_available_voices(language)

    def clear_cache(self):
        """Clear the synthesized audio cache."""
        self._cache.clear()
        logger.info("TTS cache cleared")