"""Voice service for text-to-speech generation."""

import asyncio
import logging
import os
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class TTSResult:
    """Result of TTS generation."""
    success: bool
    audio_path: str = ""
    duration: float = 0.0
    error: str = ""


# Default voices for Edge TTS
DEFAULT_VOICES = {
    "es": "es-ES-ElviraNeural",
    "es-mx": "es-MX-DaliaNeural",
    "en": "en-US-JennyNeural",
    "en-gb": "en-GB-SoniaNeural",
    "pt": "pt-PT-RaquelNeural",
    "fr": "fr-FR-DeniseNeural",
    "de": "de-DE-KatjaNeural",
    "it": "it-IT-ElsaNeural",
}


class VoiceService:
    """Service for text-to-speech generation using Edge TTS."""

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or "/home/jonathanh/proyectos/mis-redes-sociales/data/audio"
        os.makedirs(self.output_dir, exist_ok=True)

    async def generate_tts(
        self,
        text: str,
        voice_name: str = None,
        language: str = "es",
        rate: str = "+0%",
        volume: str = "+0%",
        output_filename: str = None,
    ) -> TTSResult:
        """Generate audio from text using Edge TTS (free, no API key needed).

        Args:
            text: Text to convert to speech
            voice_name: Edge TTS voice name (auto-detected from language if not provided)
            language: Language code for auto voice selection
            rate: Speech rate adjustment (e.g., "+10%", "-5%")
            volume: Volume adjustment (e.g., "+10%")
            output_filename: Optional output filename (without extension)

        Returns:
            TTSResult with audio path and duration
        """
        try:
            import edge_tts

            if not voice_name:
                voice_name = DEFAULT_VOICES.get(language, "es-ES-ElviraNeural")

            if not output_filename:
                import hashlib
                import time
                content_hash = hashlib.md5(f"{text}{time.time()}".encode()).hexdigest()[:12]
                output_filename = f"tts_{content_hash}"

            output_path = os.path.join(self.output_dir, f"{output_filename}.mp3")

            communicate = edge_tts.Communicate(
                text=text,
                voice=voice_name,
                rate=rate,
                volume=volume,
            )
            await communicate.save(output_path)

            # Get audio duration
            duration = self._get_audio_duration(output_path)

            logger.info(f"TTS generated: {output_path} (duration: {duration:.1f}s)")

            return TTSResult(
                success=True,
                audio_path=output_path,
                duration=duration,
            )

        except Exception as e:
            logger.error(f"TTS generation failed: {e}")
            return TTSResult(success=False, error=str(e))

    def _get_audio_duration(self, audio_path: str) -> float:
        """Get duration of audio file in seconds."""
        # Try ffprobe first (most reliable)
        try:
            import subprocess
            result = subprocess.run(
                [
                    "ffprobe", "-v", "quiet", "-show_entries",
                    "format=duration", "-of",
                    "default=noprint_wrappers=1:nokey=1", audio_path
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode == 0:
                return float(result.stdout.strip())
        except Exception:
            pass
        
        # Fallback: try mutagen
        try:
            from mutagen.mp3 import MP3
            audio = MP3(audio_path)
            return audio.info.length
        except Exception:
            return 0.0

    async def generate_subtitles_from_tts(
        self,
        text: str,
        voice_name: str = None,
        language: str = "es",
        output_path: str = None,
    ) -> str:
        """Generate SRT subtitle file from text.

        Simple approach: each sentence becomes a subtitle segment with
        estimated timing based on text length and average speech rate.

        Args:
            text: Text that was used for TTS
            voice_name: Voice used (for timing estimation)
            language: Language code
            output_path: Path to save SRT file

        Returns:
            Path to SRT file
        """
        if not output_path:
            output_path = os.path.join(self.output_dir, "subtitles.srt")

        # Split text into sentences/segments
        segments = self._split_into_segments(text)

        # Estimate timing: ~150 words per minute for Spanish
        # ~2.5 words per second, so each word ~0.4 seconds
        words_per_second = 2.5

        srt_content = ""
        current_time = 0.0

        for i, segment in enumerate(segments, 1):
            words = segment.split()
            duration = max(len(words) / words_per_second, 2.0)  # min 2 seconds

            start_time = self._format_srt_time(current_time)
            end_time = self._format_srt_time(current_time + duration)

            srt_content += f"{i}\n"
            srt_content += f"{start_time} --> {end_time}\n"
            srt_content += f"{segment}\n\n"

            current_time += duration

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(srt_content.strip())

        return output_path

    def _split_into_segments(self, text: str, max_words_per_segment: int = 12) -> list[str]:
        """Split text into segments for subtitles."""
        sentences = text.replace(". ", ".").replace("! ", "!").replace("? ", "?")

        segments = []
        for sentence in text.split("."):
            sentence = sentence.strip()
            if not sentence:
                continue

            # Further split long sentences
            words = sentence.split()
            if len(words) > max_words_per_segment:
                for i in range(0, len(words), max_words_per_segment):
                    segment = " ".join(words[i:i + max_words_per_segment])
                    segments.append(segment)
            else:
                segments.append(sentence)

        return segments if segments else [text]

    def _format_srt_time(self, seconds: float) -> str:
        """Format seconds as SRT time (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def get_available_voices(self) -> dict:
        """Get list of available voices by language."""
        return DEFAULT_VOICES.copy()


# Singleton
_service: Optional[VoiceService] = None


def get_voice_service() -> VoiceService:
    """Get singleton voice service."""
    global _service
    if _service is None:
        _service = VoiceService()
    return _service
