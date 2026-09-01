"""Video generation service using ffmpeg."""

import os
import logging
import asyncio
import hashlib
import time
import subprocess
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class VideoGenerationResult:
    """Result of video generation."""
    success: bool
    video_url: str | None = None
    provider: str = ""
    error: str = ""


class VideoGenerationService:
    """Service for generating videos from images."""

    def __init__(self):
        self.output_dir = "/home/jonathanh/proyectos/mis-redes-sociales/data/videos"
        os.makedirs(self.output_dir, exist_ok=True)

    async def generate(
        self,
        image_path: str,
        text_overlay: str = "",
        caption: str = "",
        duration: int = 6,
        width: int = 768,
        height: int = 1152,
    ) -> VideoGenerationResult:
        """Generate a video from an image with text overlay."""
        try:
            import hashlib
            import time
            
            # Generate unique filename
            content_hash = hashlib.md5(f"{image_path}{text_overlay}{time.time()}".encode()).hexdigest()[:12]
            output_filename = f"{content_hash}.mp4"
            output_path = f"{self.output_dir}/{output_filename}"
            
            # Check if input image exists
            if not os.path.exists(image_path):
                return VideoGenerationResult(success=False, error="Input image not found")
            
            # Generate video using ffmpeg
            success = await self._create_video_with_ffmpeg(
                image_path=image_path,
                output_path=output_path,
                text_overlay=text_overlay,
                duration=duration,
                width=width,
                height=height,
            )
            
            if success and os.path.exists(output_path):
                return VideoGenerationResult(
                    success=True,
                    video_url=f"/videos/{output_filename}",
                    provider="ffmpeg",
                )
            else:
                return VideoGenerationResult(success=False, error="Video generation failed")
                
        except Exception as e:
            logger.error(f"Video generation failed: {e}")
            return VideoGenerationResult(success=False, error=str(e))

    async def _create_video_with_ffmpeg(
        self,
        image_path: str,
        output_path: str,
        text_overlay: str,
        duration: int,
        width: int,
        height: int,
    ) -> bool:
        """Create video from image using ffmpeg."""
        try:
            # Build ffmpeg command
            # Loop the image for the duration and add text overlay
            cmd = [
                "ffmpeg", "-y",
                "-loop", "1",
                "-i", image_path,
                "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2",
                "-t", str(duration),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-movflags", "+faststart",
            ]
            
            # Add text overlay if provided
            if text_overlay:
                # Escape special characters for ffmpeg drawtext
                safe_text = text_overlay.replace(":", "\\:").replace("'", "")
                cmd.extend([
                    "-vf", f"drawtext=text='{safe_text}':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.5"
                ])
            
            cmd.append(output_path)
            
            # Run ffmpeg
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                logger.info(f"Video generated: {output_path}")
                return True
            else:
                logger.error(f"ffmpeg error: {stderr.decode()}")
                return False
                
        except Exception as e:
            logger.error(f"ffmpeg execution failed: {e}")
            return False


# Singleton
_service: VideoGenerationService | None = None


def get_video_service() -> VideoGenerationService:
    """Get singleton video service."""
    global _service
    if _service is None:
        _service = VideoGenerationService()
    return _service