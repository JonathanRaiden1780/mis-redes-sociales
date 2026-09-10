"""Image generation service using free APIs."""

import logging
import os
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class ImageGenResult:
    """Result of image generation."""
    success: bool
    image_path: str = ""
    image_url: str = ""
    model_used: str = ""
    error: str = ""


class ImageGenerationService:
    """Service for generating images using free AI services."""

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or "/home/jonathanh/proyectos/mis-redes-sociales/data/images"
        os.makedirs(self.output_dir, exist_ok=True)
        self.hf_api_key = os.getenv("HF_API_KEY", "")

    async def generate(
        self,
        prompt: str,
        negative_prompt: str = "",
        width: int = 1080,
        height: int = 1920,
        model: str = "auto",
        output_filename: str = None,
    ) -> ImageGenResult:
        """Generate an image from a text prompt.

        Tries multiple free services:
        1. HuggingFace Inference API (free tier)
        2. Local Stable Diffusion (if available)

        Args:
            prompt: Text description of the image
            negative_prompt: Things to avoid in the image
            width: Image width
            height: Image height
            model: Model to use (auto picks best available)
            output_filename: Optional output filename

        Returns:
            ImageGenResult with image path
        """
        # Try HuggingFace first
        if self.hf_api_key:
            result = await self._generate_with_huggingface(
                prompt, negative_prompt, width, height, model
            )
            if result.success:
                return result

        # Try local Stable Diffusion
        result = await self._generate_with_local_sd(prompt, negative_prompt, width, height)
        if result.success:
            return result

        return ImageGenResult(
            success=False,
            error="No image generation service available. Set HF_API_KEY or start SD WebUI.",
        )

    async def _generate_with_huggingface(
        self,
        prompt: str,
        negative_prompt: str,
        width: int,
        height: int,
        model: str,
    ) -> ImageGenResult:
        """Generate image using HuggingFace Inference API."""
        try:
            import httpx

            # Stable Diffusion XL free inference
            models = [
                "stabilityai/stable-diffusion-xl-base-1.0",
                "black-forest-labs/FLUX.1-dev",
                "stabilityai/stable-diffusion-3.5-large",
            ]

            if model != "auto":
                models = [model] + models

            headers = {"Authorization": f"Bearer {self.hf_api_key}"}

            async with httpx.AsyncClient(timeout=120.0) as client:
                for model_id in models:
                    API_URL = f"https://api-inference.huggingface.co/models/{model_id}"

                    payload = {
                        "inputs": prompt,
                        "parameters": {
                            "width": min(width, 1024),
                            "height": min(height, 1024),
                            "num_inference_steps": 30,
                        },
                    }

                    if negative_prompt:
                        payload["parameters"]["negative_prompt"] = negative_prompt

                    response = await client.post(
                        API_URL,
                        headers=headers,
                        json=payload,
                    )

                    if response.status_code == 200 and response.content:
                        # Save image
                        import hashlib
                        import time
                        content_hash = hashlib.md5(
                            f"{prompt}{time.time()}".encode()
                        ).hexdigest()[:12]

                        output_path = os.path.join(
                            self.output_dir,
                            f"hf_{content_hash}.png",
                        )

                        with open(output_path, "wb") as f:
                            f.write(response.content)

                        return ImageGenResult(
                            success=True,
                            image_path=output_path,
                            image_url=f"/images/hf_{content_hash}.png",
                            model_used=model_id,
                        )

                    logger.warning(
                        f"HF model {model_id} failed: {response.status_code}"
                    )

            return ImageGenResult(
                success=False,
                error="All HF models failed",
            )

        except Exception as e:
            logger.error(f"HF image generation failed: {e}")
            return ImageGenResult(success=False, error=str(e))

    async def _generate_with_local_sd(
        self,
        prompt: str,
        negative_prompt: str,
        width: int,
        height: int,
    ) -> ImageGenResult:
        """Generate image using local Stable Diffusion WebUI."""
        try:
            import httpx

            # Try Automatic1111 / Forge
            sd_urls = [
                "http://localhost:7860",
                "http://localhost:7861",
                "http://localhost:8188",
            ]

            for base_url in sd_urls:
                try:
                    async with httpx.AsyncClient(timeout=5.0) as client:
                        # Check if SD is available
                        response = await client.get(f"{base_url}/sdapi/v1/sd-models")
                        if response.status_code != 200:
                            continue

                        # Generate image
                        payload = {
                            "prompt": prompt,
                            "negative_prompt": negative_prompt,
                            "width": width,
                            "height": height,
                            "steps": 30,
                            "cfg_scale": 7,
                            "batch_size": 1,
                            "n_iter": 1,
                        }

                        response = await client.post(
                            f"{base_url}/sdapi/v1/txt2img",
                            json=payload,
                        )

                        if response.status_code == 200:
                            import base64
                            import hashlib
                            import time

                            data = response.json()
                            img_data = base64.b64decode(data["images"][0])

                            content_hash = hashlib.md5(
                                f"{prompt}{time.time()}".encode()
                            ).hexdigest()[:12]

                            output_path = os.path.join(
                                self.output_dir,
                                f"sd_{content_hash}.png",
                            )

                            with open(output_path, "wb") as f:
                                f.write(img_data)

                            return ImageGenResult(
                                success=True,
                                image_path=output_path,
                                image_url=f"/images/sd_{content_hash}.png",
                                model_used="local_sd",
                            )

                except Exception as e:
                    logger.debug(f"SD at {base_url} not available: {e}")
                    continue

            return ImageGenResult(
                success=False,
                error="No local SD WebUI found",
            )

        except Exception as e:
            logger.error(f"Local SD generation failed: {e}")
            return ImageGenResult(success=False, error=str(e))

    def get_available_models(self) -> dict:
        """Get list of available image generation models."""
        models = {}

        if self.hf_api_key:
            models["huggingface"] = {
                "name": "HuggingFace (SDXL/FLUX)",
                "free": True,
                "limit": "1000 requests/day",
            }

        # Check local SD
        try:
            import httpx
            for port in [7860, 7861, 8188]:
                try:
                    response = httpx.get(
                        f"http://localhost:{port}/sdapi/v1/sd-models",
                        timeout=2,
                    )
                    if response.status_code == 200:
                        models["local_sd"] = {
                            "name": f"Local SD WebUI (port {port})",
                            "free": True,
                            "limit": "Unlimited",
                        }
                        break
                except Exception:
                    continue
        except Exception:
            pass

        return models


# Singleton
_service: Optional[ImageGenerationService] = None


def get_image_generation_service() -> ImageGenerationService:
    """Get image generation service singleton."""
    global _service
    if _service is None:
        _service = ImageGenerationService()
    return _service
