"""Image generation service with reference image enhancement."""

import os
import logging
import hashlib
import time
import httpx
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class ImageGenerationResult:
    """Result of image generation."""
    success: bool
    image_url: str | None = None
    provider: str = ""
    error: str = ""


class ImageGenerationService:
    """Service for generating images using multiple providers."""

    def __init__(self):
        self.output_dir = "/home/jonathanh/proyectos/mis-redes-sociales/data/images"
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.uploads_dir = "/home/jonathanh/proyectos/mis-redes-sociales/data/uploads"

    async def generate(
        self,
        prompt: str,
        width: int = 768,
        height: int = 1152,
        reference_image: str | None = None,
    ) -> ImageGenerationResult:
        """Generate an image. If reference_image exists, enhance it. Otherwise generate from prompt."""
        
        # If reference image exists, enhance it
        if reference_image:
            ref_path = f"{self.uploads_dir}/{reference_image.split('/')[-1]}"
            if os.path.exists(ref_path):
                return await self._enhance_reference(ref_path, prompt, width, height)
        
        # Generate from prompt using Pollinations.ai
        return await self._generate_from_prompt(prompt, width, height)

    async def _enhance_reference(
        self,
        ref_path: str,
        prompt: str,
        width: int,
        height: int,
    ) -> ImageGenerationResult:
        """Enhance a reference image with filters and resize for social media."""
        try:
            from PIL import Image, ImageEnhance, ImageFilter
            
            # Open reference image
            img = Image.open(ref_path)
            img = img.convert("RGB")
            
            # Resize to target dimensions
            img = img.resize((width, height), Image.Resampling.LANCZOS)
            
            # Apply enhancements for professional look
            # Sharpen
            img = img.filter(ImageFilter.SHARPEN)
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.2)
            
            # Enhance brightness
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.1)
            
            # Enhance color saturation
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.15)
            
            # Save enhanced image
            filename = f"enhanced_{hashlib.md5(f'{ref_path}{prompt}{time.time()}'.encode()).hexdigest()[:12]}.png"
            save_path = f"{self.output_dir}/{filename}"
            img.save(save_path, "PNG", quality=95)
            
            return ImageGenerationResult(
                success=True,
                image_url=f"/images/{filename}",
                provider="pillow_enhance",
            )
            
        except Exception as e:
            logger.error(f"Image enhancement failed: {e}")
            return ImageGenerationResult(success=False, error=str(e))

    async def _generate_from_prompt(
        self,
        prompt: str,
        width: int,
        height: int,
    ) -> ImageGenerationResult:
        """Generate image from prompt using Pollinations.ai."""
        try:
            encoded_prompt = prompt.replace(" ", "%20").replace(",", "%2C")
            url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
            
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.get(url)
                
                if response.status_code == 200 and response.headers.get("content-type", "").startswith("image/"):
                    filename = f"{hashlib.md5(f'{prompt}{time.time()}'.encode()).hexdigest()[:12]}.png"
                    save_path = f"{self.output_dir}/{filename}"
                    
                    with open(save_path, "wb") as f:
                        f.write(response.content)
                    
                    return ImageGenerationResult(
                        success=True,
                        image_url=f"/images/{filename}",
                        provider="pollinations",
                    )
                    
        except Exception as e:
            logger.error(f"Pollinations generation failed: {e}")
        
        return ImageGenerationResult(success=False, error="Generation failed")


# Singleton
_service: ImageGenerationService | None = None


def get_image_service() -> ImageGenerationService:
    """Get singleton image service."""
    global _service
    if _service is None:
        _service = ImageGenerationService()
    return _service