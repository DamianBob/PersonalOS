"""
Voice Transcription

Uses faster-whisper for local voice transcription.
"""

import asyncio
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class VoiceTranscriber:
    """
    Transcribes audio files using faster-whisper.

    faster-whisper is a reimplementation of OpenAI's Whisper
    that runs 4x faster with lower memory usage.
    """

    def __init__(
        self,
        model: str = "base.en",
        device: str = "cuda",
        compute_type: str = "float16"
    ):
        """
        Initialize the transcriber.

        Args:
            model: Whisper model name (tiny, base, small, medium, large)
            device: Device to use (cuda, cpu)
            compute_type: Compute type (float16, int8, etc.)
        """
        self.model_name = model
        self.device = device
        self.compute_type = compute_type
        self._model = None

    def _load_model(self):
        """Lazy load the model."""
        if self._model is None:
            try:
                from faster_whisper import WhisperModel
                logger.info(f"Loading Whisper model: {self.model_name}")
                self._model = WhisperModel(
                    self.model_name,
                    device=self.device,
                    compute_type=self.compute_type
                )
                logger.info("Whisper model loaded")
            except Exception as e:
                logger.error(f"Failed to load Whisper model: {e}")
                # Try CPU fallback
                try:
                    from faster_whisper import WhisperModel
                    logger.info("Trying CPU fallback...")
                    self._model = WhisperModel(
                        self.model_name,
                        device="cpu",
                        compute_type="int8"
                    )
                    logger.info("Whisper model loaded (CPU)")
                except Exception as e2:
                    logger.error(f"CPU fallback also failed: {e2}")
                    raise

    async def transcribe(
        self,
        audio_path: Path,
        language: Optional[str] = None
    ) -> Optional[str]:
        """
        Transcribe an audio file.

        Args:
            audio_path: Path to audio file
            language: Optional language code (e.g., "en")

        Returns:
            Transcribed text or None if failed
        """
        if not audio_path.exists():
            logger.error(f"Audio file not found: {audio_path}")
            return None

        # Run transcription in thread pool to not block
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self._transcribe_sync,
            audio_path,
            language
        )

    def _transcribe_sync(
        self,
        audio_path: Path,
        language: Optional[str]
    ) -> Optional[str]:
        """
        Synchronous transcription (runs in thread pool).

        Args:
            audio_path: Path to audio file
            language: Optional language code

        Returns:
            Transcribed text or None
        """
        try:
            self._load_model()

            # Transcribe
            segments, info = self._model.transcribe(
                str(audio_path),
                language=language,
                beam_size=5,
                best_of=5,
                vad_filter=True,
                vad_parameters=dict(
                    min_silence_duration_ms=500
                )
            )

            # Collect all segments
            text_parts = []
            for segment in segments:
                text_parts.append(segment.text.strip())

            text = " ".join(text_parts)
            logger.debug(f"Transcribed: {text[:100]}...")

            return text if text else None

        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return None

    def is_available(self) -> bool:
        """Check if faster-whisper is available."""
        try:
            import faster_whisper
            return True
        except ImportError:
            return False
