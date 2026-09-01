"""Image generation service with reference image support."""

import os
import logging
import httpx
from dataclasses import dataclass, field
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

    async def generate(
        self,
        prompt: str,
        width: int = 768,
        height: int = 1152,
        reference_image: str | None = None,
    ) -> ImageGenerationResult:
        """Generate an image using the best available provider."""
        
        # Try Pollinations.ai (free, no API key required)
        result = await self._try_pollinations(prompt, width, height, reference_image)
        if result.success:
            return result
        
        # Fallback: return placeholder
        return ImageGenerationResult(
            success=False,
            error="No image generation provider available",
        )

    async def _try_pollinations(
        self,
        prompt: str,
        width: int,
        height: int,
        reference_image: str | None = None,
    ) -> ImageGenerationResult:
        """Try generating image with Pollinations.ai (free)."""
        try:
            # Pollinations.ai - free image generation API
            encoded_prompt = prompt.replace(" ", "%20").replace(",", "%2C")
            url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
            
            async with httpx.AsyncClient(timeout=60) as client:
                # Pollinations returns the image directly
                response = await client.get(url)
                
                if response.status_code == 200 and response.headers.get("content-type", "").startswith("image/"):
                    # Save image locally
                    import hashlib
                    filename = hashlib.md5(prompt.encode()).hexdigest()[:12]
                    save_path = f"{self.output_dir}/{filename}.png"
                    
                    with open(save_path, "wb") as f:
                        f.write(response.content)
                    
                    return ImageGenerationResult(
                        success=True,
                        image_url=f"/images/{filename}.png",
                        provider="pollinations",
                    )
                else:
                    logger.warning(f"Pollinations returned status {response.status_code}")
                    
        except Exception as e:
            logger.error(f"Pollinations generation failed: {e}")
        
        return ImageGenerationResult(success=False, error="Pollinations failed")


# Singleton
_service: ImageGenerationService | None = None


def get_image_service() -> ImageGenerationService:
    """Get singleton image service."""
    global _service
    if _service is None:
        _service = ImageGenerationService()
    return _service