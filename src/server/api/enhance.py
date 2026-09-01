"""Image enhancement service."""

import os
import logging
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class EnhancementResult:
    """Result of image enhancement."""
    success: bool
    enhanced_url: str = ""
    error: str = ""


class ImageEnhancementService:
    """Service for enhancing product images."""

    def __init__(self):
        self.output_dir = "/home/jonathanh/proyectos/mis-redes-sociales/data/enhanced"
        os.makedirs(self.output_dir, exist_ok=True)

    async def enhance(
        self,
        image_path: str,
        sharpen: bool = True,
        contrast: float = 1.2,
        brightness: float = 1.1,
        saturation: float = 1.1,
    ) -> EnhancementResult:
        """Enhance a product image."""
        try:
            from PIL import Image, ImageEnhance, ImageFilter
            import hashlib
            import time
            
            # Open image
            img = Image.open(image_path)
            
            # Convert to RGB if necessary
            if img.mode != "RGB":
                img = img.convert("RGB")
            
            # Apply enhancements
            if sharpen:
                img = img.filter(ImageFilter.SHARPEN)
            
            # Enhance contrast
            if contrast != 1.0:
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(contrast)
            
            # Enhance brightness
            if brightness != 1.0:
                enhancer = ImageEnhance.Brightness(img)
                img = enhancer.enhance(brightness)
            
            # Enhance saturation
            if saturation != 1.0:
                enhancer = ImageEnhance.Color(img)
                img = enhancer.enhance(saturation)
            
            # Generate output filename
            content_hash = hashlib.md5(f"{image_path}{time.time()}".encode()).hexdigest()[:12]
            filename = f"enhanced_{content_hash}.png"
            output_path = os.path.join(self.output_dir, filename)
            
            # Save enhanced image
            img.save(output_path, "PNG", quality=95)
            
            logger.info(f"Image enhanced: {output_path}")
            
            return EnhancementResult(
                success=True,
                enhanced_url=f"/enhanced/{filename}",
            )
            
        except Exception as e:
            logger.error(f"Image enhancement failed: {e}")
            return EnhancementResult(success=False, error=str(e))


# Singleton
_service: ImageEnhancementService | None = None


def get_enhancement_service() -> ImageEnhancementService:
    """Get singleton enhancement service."""
    global _service
    if _service is None:
        _service = ImageEnhancementService()
    return _service