"""
Edge TTS Provider - Wrapper around the edge-tts library.

Provides text-to-speech synthesis using Microsoft Edge's online TTS service.
"""

from __future__ import annotations

import logging
from typing import Optional

from tts.tts_engine import TTSProvider

logger = logging.getLogger("petpal.tts.edge")


class EdgeTTSProvider(TTSProvider):
    """TTS provider using the edge-tts library."""

    def __init__(self):
        self._available: Optional[bool] = None

    def _check_available(self):
        """Check if edge-tts is installed and cache the result."""
        if self._available is not None:
            return self._available
        try:
            import edge_tts  # noqa: F401

            self._available = True
        except ImportError:
            self._available = False
            logger.warning("edge-tts is not installed")
        return self._available

    async def synthesize(
        self, text: str, voice_id: str, rate: str = "+0%", pitch: str = "+0Hz"
    ) -> bytes:
        """Synthesize text to MP3 audio using edge-tts.

        Args:
            text: Text to synthesize.
            voice_id: Edge TTS voice name (e.g., "zh-CN-XiaoxiaoNeural").
            rate: Speaking rate (e.g., "+0%", "-10%", "+20%").
            pitch: Pitch adjustment (e.g., "+0Hz", "-20Hz", "+30Hz").

        Returns:
            MP3 audio bytes.

        Raises:
            RuntimeError: If edge-tts is not installed.
        """
        if not self._check_available():
            raise RuntimeError(
                "edge-tts is not installed. "
                "Install with: pip install edge-tts>=6.1.0"
            )

        import edge_tts

        communicate = edge_tts.Communicate(
            text=text,
            voice=voice_id,
            rate=rate,
            pitch=pitch,
        )

        audio_chunks: list[bytes] = []
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_chunks.append(chunk["data"])

        return b"".join(audio_chunks)

    async def get_available_voices(self, language: str = "zh") -> list[dict]:
        """Get available voices from edge-tts, filtered by language.

        Args:
            language: Language code prefix to filter by (e.g., "zh", "en").
                      Pass empty string to get all voices.

        Returns:
            List of voice info dictionaries.

        Raises:
            RuntimeError: If edge-tts is not installed.
        """
        if not self._check_available():
            raise RuntimeError(
                "edge-tts is not installed. "
                "Install with: pip install edge-tts>=6.1.0"
            )

        import edge_tts

        all_voices = await edge_tts.list_voices()
        if language:
            filtered = [
                v for v in all_voices
                if v.get("Locale", "").startswith(language)
            ]
        else:
            filtered = list(all_voices)

        logger.debug(f"Found {len(filtered)} voices for language={language!r}")
        return filtered