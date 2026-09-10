"""Background music generation service using free APIs."""

import logging
import os
import tempfile
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class BGMResult:
    """Result of background music generation."""
    success: bool
    audio_path: str = ""
    duration: float = 0.0
    error: str = ""


class BGMService:
    """Service for generating background music using free APIs."""

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or "/home/jonathanh/proyectos/mis-redes-sociales/data/bgm"
        os.makedirs(self.output_dir, exist_ok=True)

    async def generate_from_prompt(
        self,
        prompt: str,
        duration: int = 30,
        genre: str = "cinematic",
        mood: str = "upbeat",
        output_filename: str = None,
    ) -> BGMResult:
        """Generate background music from a text description.

        Uses HuggingFace Inference API (free tier) for music generation.

        Args:
            prompt: Description of the music (e.g., "upbeat summer pop")
            duration: Duration in seconds (max 30 for free tier)
            genre: Music genre hint
            mood: Music mood
            output_filename: Optional output filename

        Returns:
            BGMResult with audio path and duration
        """
        try:
            # Try HuggingFace Inference API (free)
            result = await self._generate_with_huggingface(prompt, duration)
            if result.success:
                return result

            # Fallback: generate with local tools
            return await self._generate_with_local(prompt, duration, genre, mood)

        except Exception as e:
            logger.error(f"BGM generation failed: {e}")
            return BGMResult(success=False, error=str(e))

    async def _generate_with_huggingface(
        self,
        prompt: str,
        duration: int = 30,
        output_filename: str = None,
    ) -> BGMResult:
        """Generate music using HuggingFace Inference API (free tier)."""
        try:
            import httpx

            # HuggingFace Inference API endpoint for MusicGen
            # Free tier: 1000 requests/day
            API_URL = "https://api-inference.huggingface.co/models/facebook/musicgen-small"
            
            # Get API key from environment (optional for free tier)
            api_key = os.getenv("HF_API_KEY", "")
            headers = {}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"

            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    API_URL,
                    headers=headers,
                    json={
                        "inputs": prompt,
                        "parameters": {
                            "duration": min(duration, 30),  # max 30s for free
                        },
                    },
                )

            if response.status_code == 200:
                # Save audio
                if not output_filename:
                    import hashlib
                    import time
                    content_hash = hashlib.md5(f"{prompt}{time.time()}".encode()).hexdigest()[:12]
                    output_filename = f"bgm_{content_hash}"

                output_path = os.path.join(self.output_dir, f"{output_filename}.wav")
                with open(output_path, "wb") as f:
                    f.write(response.content)

                return BGMResult(
                    success=True,
                    audio_path=output_path,
                    duration=duration,
                )
            else:
                logger.warning(f"HF API returned {response.status_code}: {response.text[:200]}")
                return BGMResult(success=False, error=f"HF API error: {response.status_code}")

        except Exception as e:
            logger.warning(f"HuggingFace generation failed: {e}")
            return BGMResult(success=False, error=str(e))

    async def _generate_with_local(
        self,
        prompt: str,
        duration: int,
        genre: str,
        mood: str,
    ) -> BGMResult:
        """Generate simple background music locally using pydub."""
        try:
            from pydub import AudioSegment
            from pydub.generators import Sine, Square, Sawtooth
            import random

            # Create a simple ambient track based on mood
            base_freq = {
                "upbeat": 440,      # A4
                "calm": 330,        # E4
                "dramatic": 220,    # A3
                "happy": 523,       # C5
                "sad": 262,         # C4
            }.get(mood, 440)

            # Generate simple melody
            segment_duration = 1000  # 1 second per segment
            total_segments = duration

            # Create base track
            track = AudioSegment.silent(duration=0)

            for i in range(total_segments):
                # Vary frequency slightly for interest
                freq_variation = random.uniform(-50, 50)
                freq = base_freq + freq_variation

                # Generate tone
                if genre in ["electronic", "synth"]:
                    tone = Square(freq).to_audio_segment(duration=segment_duration)
                elif genre in ["ambient", "calm"]:
                    tone = Sine(freq).to_audio_segment(duration=segment_duration)
                else:
                    tone = Sawtooth(freq).to_audio_segment(duration=segment_duration)

                # Fade in/out
                tone = tone.fade_in(200).fade_out(200)

                # Lower volume
                tone = tone - 15  # dB

                track += tone

            # Export
            import hashlib
            import time
            content_hash = hashlib.md5(f"{prompt}{time.time()}".encode()).hexdigest()[:12]
            output_filename = f"bgm_local_{content_hash}"
            output_path = os.path.join(self.output_dir, f"{output_filename}.wav")

            track.export(output_path, format="wav")

            return BGMResult(
                success=True,
                audio_path=output_path,
                duration=duration,
            )

        except Exception as e:
            logger.error(f"Local BGM generation failed: {e}")
            return BGMResult(success=False, error=str(e))

    def mix_with_audio(
        self,
        bgm_path: str,
        voice_path: str,
        output_path: str = None,
        bgm_volume: float = 0.2,
    ) -> str:
        """Mix background music with voice audio using ffmpeg directly.

        Args:
            bgm_path: Path to background music
            voice_path: Path to voice audio
            output_path: Output path (optional)
            bgm_volume: Volume of background music (0.0 - 1.0)

        Returns:
            Path to mixed audio
        """
        try:
            import subprocess

            # Get ffmpeg path
            ffmpeg_path = os.getenv("FFMPEG_PATH", "/home/jonathanh/bin/ffmpeg")
            ffprobe_path = os.getenv("FFPROBE_PATH", "/home/jonathanh/bin/ffprobe")

            if not output_path:
                base, ext = os.path.splitext(voice_path)
                output_path = f"{base}_mixed{ext}"

            # Use ffmpeg to mix: overlay BGM with voice
            cmd = [
                ffmpeg_path, "-y",
                "-i", voice_path,
                "-i", bgm_path,
                "-filter_complex",
                f"[1:a]volume={bgm_volume}[bgm];[0:a][bgm]amix=inputs=2:duration=first",
                "-c:a", "libmp3lame",
                "-q:a", "4",
                output_path,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

            if result.returncode == 0 and os.path.exists(output_path):
                return output_path

            logger.error(f"ffmpeg mix failed: {result.stderr[:200]}")
            return voice_path

        except Exception as e:
            logger.error(f"Audio mixing failed: {e}")
            return voice_path

    def get_free_music_sources(self) -> dict:
        """Get list of free music generation sources."""
        return {
            "huggingface": {
                "name": "HuggingFace MusicGen",
                "url": "https://huggingface.co/models/facebook/musicgen-small",
                "free": True,
                "limit": "1000 requests/day",
            },
            "local": {
                "name": "Local Generator",
                "url": "Built-in",
                "free": True,
                "limit": "Unlimited",
            },
        }


# Singleton
_service: Optional[BGMService] = None


def get_bgm_service() -> BGMService:
    """Get singleton BGM service."""
    global _service
    if _service is None:
        _service = BGMService()
    return _service
