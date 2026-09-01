"""Video generation service using Pillow + imageio."""

import os
import logging
import hashlib
import time
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class VideoGenerationResult:
    """Result of video generation."""
    success: bool
    video_url: str = ""
    error: str = ""


class VideoGenerationService:
    """Service for generating videos from images using Pillow."""

    def __init__(self):
        self.output_dir = "/home/jonathanh/proyectos/mis-redes-sociales/data/videos"
        os.makedirs(self.output_dir, exist_ok=True)

    async def generate(
        self,
        image_path: str,
        text_overlay: str = "",
        duration: int = 6,
        width: int = 768,
        height: int = 1152,
    ) -> VideoGenerationResult:
        """Generate a video from an image with text overlay."""
        try:
            from PIL import Image, ImageDraw, ImageFont
            import imageio
            import numpy as np
            
            # Generate unique filename
            content_hash = hashlib.md5(f"{image_path}{text_overlay}{time.time()}".encode()).hexdigest()[:12]
            output_filename = f"{content_hash}.mp4"
            output_path = f"{self.output_dir}/{output_filename}"
            
            # Check if input image exists
            full_image_path = image_path
            if not os.path.exists(full_image_path):
                alt_path = f"/home/jonathanh/proyectos/mis-redes-sociales/data/images/{os.path.basename(image_path)}"
                if os.path.exists(alt_path):
                    full_image_path = alt_path
                else:
                    return VideoGenerationResult(success=False, error=f"Input image not found: {image_path}")
            
            # Open and resize image
            img = Image.open(full_image_path)
            img = img.convert("RGB")
            img = img.resize((width, height), Image.Resampling.LANCZOS)
            
            # Add text overlay
            if text_overlay:
                draw = ImageDraw.Draw(img)
                
                # Try to load a font, fall back to default
                try:
                    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
                except Exception:
                    try:
                        font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 48)
                    except Exception:
                        font = ImageFont.load_default()
                
                # Calculate text position (centered)
                bbox = draw.textbbox((0, 0), text_overlay, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (width - text_width) // 2
                y = (height - text_height) // 2
                
                # Draw text with background box
                padding = 20
                draw.rectangle(
                    [x - padding, y - padding, x + text_width + padding, y + text_height + padding],
                    fill=(0, 0, 0)
                )
                draw.text((x, y), text_overlay, fill=(255, 255, 255), font=font)
            
            # Create video frames (loop image for duration at 24 fps)
            fps = 24
            num_frames = duration * fps
            frames = [np.array(img)] * num_frames
            
            # Save as MP4 using imageio
            writer = imageio.get_writer(output_path, fps=fps, quality=8)
            for frame in frames:
                writer.append_data(frame)
            writer.close()
            
            logger.info(f"Video generated: {output_path}")
            
            return VideoGenerationResult(
                success=True,
                video_url=f"/videos/{output_filename}",
            )
                
        except Exception as e:
            logger.error(f"Video generation failed: {e}")
            return VideoGenerationResult(success=False, error=str(e))


# Singleton
_service: VideoGenerationService | None = None


def get_video_service() -> VideoGenerationService:
    """Get singleton video service."""
    global _service
    if _service is None:
        _service = VideoGenerationService()
    return _service