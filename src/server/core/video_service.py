"""Advanced video generation with reference image support."""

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
    """Service for generating animated videos with reference images."""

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
        animation: str = "zoom_in",
        reference_image: str | None = None,
    ) -> VideoGenerationResult:
        """Generate an animated video from an image with optional reference."""
        try:
            from PIL import Image, ImageDraw, ImageFont
            import imageio
            import numpy as np
            
            # Generate unique filename
            content_hash = hashlib.md5(f"{image_path}{text_overlay}{time.time()}".encode()).hexdigest()[:12]
            output_filename = f"{content_hash}.mp4"
            output_path = f"{self.output_dir}/{output_filename}"
            
            # If reference image provided, use it as base
            if reference_image:
                ref_path = f"/home/jonathanh/proyectos/mis-redes-sociales/data/uploads/{reference_image.split('/')[-1]}"
                if os.path.exists(ref_path):
                    img = Image.open(ref_path)
                    img = img.convert("RGB")
                    img = img.resize((width, height), Image.Resampling.LANCZOS)
                    
                    # Create frames with the reference image + animations
                    fps = 24
                    num_frames = duration * fps
                    frames = []
                    
                    for i in range(num_frames):
                        progress = i / num_frames
                        frame = self._apply_zoom_in(img, progress, width, height)
                        if text_overlay:
                            frame = self._add_animated_text(frame, text_overlay, progress, width, height)
                        frames.append(np.array(frame))
                    
                    writer = imageio.get_writer(output_path, fps=fps, quality=8)
                    for frame in frames:
                        writer.append_data(frame)
                    writer.close()
                    
                    return VideoGenerationResult(success=True, video_url=f"/videos/{output_filename}")
            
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
            
            # Create video frames with animation
            fps = 24
            num_frames = duration * fps
            frames = []
            
            for i in range(num_frames):
                progress = i / num_frames  # 0.0 to 1.0
                
                # Apply animation effect
                if animation == "zoom_in":
                    frame = self._apply_zoom_in(img, progress, width, height)
                elif animation == "zoom_out":
                    frame = self._apply_zoom_out(img, progress, width, height)
                elif animation == "pan":
                    frame = self._apply_pan(img, progress, width, height)
                elif animation == "fade":
                    frame = self._apply_fade(img, progress, width, height)
                else:
                    frame = img.copy()
                
                # Add text overlay with animation
                if text_overlay:
                    frame = self._add_animated_text(frame, text_overlay, progress, width, height)
                
                frames.append(np.array(frame))
            
            # Save as MP4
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

    def _apply_zoom_in(self, img, progress, width, height):
        """Apply zoom in effect."""
        from PIL import Image
        
        # Zoom from 1.0 to 1.3
        zoom = 1.0 + (progress * 0.3)
        
        # Calculate new size
        new_width = int(width * zoom)
        new_height = int(height * zoom)
        
        # Resize
        resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Crop center
        left = (new_width - width) // 2
        top = (new_height - height) // 2
        cropped = resized.crop((left, top, left + width, top + height))
        
        return cropped

    def _apply_zoom_out(self, img, progress, width, height):
        """Apply zoom out effect."""
        from PIL import Image
        
        # Zoom from 1.3 to 1.0
        zoom = 1.3 - (progress * 0.3)
        
        new_width = int(width * zoom)
        new_height = int(height * zoom)
        
        resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Create background and paste centered
        background = img.copy()
        left = (width - new_width) // 2
        top = (height - new_height) // 2
        background.paste(resized, (left, top))
        
        return background

    def _apply_pan(self, img, progress, width, height):
        """Apply pan (Ken Burns) effect."""
        from PIL import Image
        
        # Pan from left to right with slight zoom
        zoom = 1.1
        new_width = int(width * zoom)
        new_height = int(height * zoom)
        
        resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Calculate pan offset
        max_offset = new_width - width
        left = int(max_offset * progress)
        top = (new_height - height) // 2
        
        cropped = resized.crop((left, top, left + width, top + height))
        
        return cropped

    def _apply_fade(self, img, progress, width, height):
        """Apply fade in/out with scale."""
        from PIL import Image
        
        # Fade in during first 20%, hold, fade out during last 20%
        if progress < 0.2:
            alpha = progress / 0.2
        elif progress > 0.8:
            alpha = (1.0 - progress) / 0.2
        else:
            alpha = 1.0
        
        # Apply alpha
        faded = img.copy()
        if alpha < 1.0:
            faded = Image.blend(Image.new('RGB', (width, height), (0, 0, 0)), faded, alpha)
        
        return faded

    def _add_animated_text(self, frame, text_overlay, progress, width, height):
        """Add animated text overlay."""
        from PIL import ImageDraw, ImageFont
        
        draw = ImageDraw.Draw(frame)
        
        # Try to load a font
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
        except Exception:
            font = ImageFont.load_default()
        
        # Calculate text position
        bbox = draw.textbbox((0, 0), text_overlay, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Animate text position (slide up from bottom)
        start_y = height + text_height
        end_y = height - text_height - 40
        current_y = int(start_y + (end_y - start_y) * min(progress * 3, 1.0))
        
        x = (width - text_width) // 2
        
        # Draw text with shadow
        padding = 20
        draw.rectangle(
            [x - padding, current_y - padding, x + text_width + padding, current_y + text_height + padding],
            fill=(0, 0, 0, 180)
        )
        draw.text((x, current_y), text_overlay, fill=(255, 215, 0), font=font)
        
        return frame


# Singleton
_service: VideoGenerationService | None = None


def get_video_service() -> VideoGenerationService:
    """Get singleton video service."""
    global _service
    if _service is None:
        _service = VideoGenerationService()
    return _service