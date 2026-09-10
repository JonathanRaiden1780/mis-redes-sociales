"""Free video generation service using HuggingFace and other free APIs."""

import logging
import os
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class VideoGenResult:
    """Result of AI video generation."""
    success: bool
    video_path: str = ""
    video_url: str = ""
    duration: float = 0.0
    model_used: str = ""
    error: str = ""


class FreeVideoGenerator:
    """Generates videos using free AI services."""

    def __init__(self):
        self.hf_api_key = os.getenv("HF_API_KEY", "")
        self.output_dir = "/home/jonathanh/proyectos/mis-redes-sociales/data/ai_videos"
        os.makedirs(self.output_dir, exist_ok=True)

    async def generate_from_prompt(
        self,
        prompt: str,
        duration: int = 5,
        aspect_ratio: str = "9:16",
        model: str = "auto",
    ) -> VideoGenResult:
        """Generate video from text prompt using free services.

        Options (in order of preference):
        1. HuggingFace Inference API (free tier)
        2. Local generation (ffmpeg-based)

        Args:
            prompt: Text description of the video
            duration: Video duration in seconds (max 10 for free)
            aspect_ratio: Output aspect ratio
            model: Model to use (auto picks best available)

        Returns:
            VideoGenResult with video path
        """
        # Try HuggingFace if API key available
        if self.hf_api_key:
            result = await self._generate_with_huggingface(prompt, duration, aspect_ratio)
            if result.success:
                return result

        # Fallback: create a video with text overlay and effects
        return await self._generate_local_video(prompt, duration, aspect_ratio)

    async def _generate_with_huggingface(
        self,
        prompt: str,
        duration: int,
        aspect_ratio: str,
    ) -> VideoGenResult:
        """Generate video using HuggingFace Inference API."""
        try:
            import httpx

            # Available free models for text-to-video
            models = [
                "ali-vilab/text-to-video-ms-1.7b",
                "damo-vilab/text-to-video-ms-1.7b",
            ]

            headers = {"Authorization": f"Bearer {self.hf_api_key}"}

            async with httpx.AsyncClient(timeout=180.0) as client:
                for model in models:
                    API_URL = f"https://api-inference.huggingface.co/models/{model}"

                    response = await client.post(
                        API_URL,
                        headers=headers,
                        json={
                            "inputs": prompt,
                            "parameters": {
                                "num_frames": min(duration * 8, 40),  # 8 fps
                            },
                        },
                    )

                    if response.status_code == 200:
                        # Save video
                        import hashlib
                        import time
                        content_hash = hashlib.md5(f"{prompt}{time.time()}".encode()).hexdigest()[:12]

                        output_path = os.path.join(
                            self.output_dir,
                            f"ai_video_{content_hash}.mp4",
                        )

                        with open(output_path, "wb") as f:
                            f.write(response.content)

                        return VideoGenResult(
                            success=True,
                            video_path=output_path,
                            video_url=f"/ai_videos/ai_video_{content_hash}.mp4",
                            duration=duration,
                            model_used=model,
                        )

                    logger.warning(f"HF model {model} failed: {response.status_code}")

            return VideoGenResult(
                success=False,
                error="All HF models failed",
            )

        except Exception as e:
            logger.error(f"HF video generation failed: {e}")
            return VideoGenResult(success=False, error=str(e))

    async def _generate_local_video(
        self,
        prompt: str,
        duration: int,
        aspect_ratio: str,
    ) -> VideoGenResult:
        """Generate video locally with text overlay and effects."""
        try:
            import subprocess

            # Parse aspect ratio
            ratios = {
                "9:16": (1080, 1920),
                "16:9": (1920, 1080),
                "1:1": (1080, 1080),
            }
            width, height = ratios.get(aspect_ratio, (1080, 1920))

            import hashlib
            import time
            content_hash = hashlib.md5(f"{prompt}{time.time()}".encode()).hexdigest()[:12]
            output_path = os.path.join(
                self.output_dir,
                f"local_video_{content_hash}.mp4",
            )

            # Create video with text overlay and gradient background
            safe_prompt = prompt.replace(":", "\\:").replace("'", "'\\''")

            # Generate color based on prompt hash
            hash_val = int(content_hash[:8], 16)
            r = (hash_val >> 16) & 0xFF
            g = (hash_val >> 8) & 0xFF
            b = hash_val & 0xFF
            color = f"0x{r:02x}{g:02x}{b:02x}"

            cmd = [
                "ffmpeg", "-y",
                "-f", "lavfi",
                "-i", f"color=c={color}:s={width}x{height}:d={duration}",
                "-vf",
                f"drawtext=text='{safe_prompt[:50]}':fontcolor=white:fontsize=48:"
                f"x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.5",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-r", "30",
                output_path,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

            if result.returncode == 0 and os.path.exists(output_path):
                return VideoGenResult(
                    success=True,
                    video_path=output_path,
                    video_url=f"/ai_videos/local_video_{content_hash}.mp4",
                    duration=duration,
                    model_used="local_ffmpeg",
                )

            return VideoGenResult(success=False, error="Local video generation failed")

        except Exception as e:
            logger.error(f"Local video generation failed: {e}")
            return VideoGenResult(success=False, error=str(e))

    def get_available_models(self) -> dict:
        """Get list of available video generation models."""
        models = {
            "local": {
                "name": "Local (ffmpeg)",
                "free": True,
                "limit": "Unlimited",
                "quality": "Basic",
            },
        }

        if self.hf_api_key:
            models["huggingface"] = {
                "name": "HuggingFace Text-to-Video",
                "free": True,
                "limit": "1000 requests/day",
                "quality": "Medium",
            }

        return models


# Singleton
_generator: Optional[FreeVideoGenerator] = None


def get_free_video_generator() -> FreeVideoGenerator:
    """Get free video generator singleton."""
    global _generator
    if _generator is None:
        _generator = FreeVideoGenerator()
    return _generator
