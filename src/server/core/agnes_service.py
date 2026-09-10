"""Agnes Video Generator service client."""

import logging
import os
import time
from dataclasses import dataclass
from typing import Optional
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class AgnesResult:
    """Result of Agnes generation."""
    success: bool
    output_path: str = ""
    output_url: str = ""
    task_id: str = ""
    error: str = ""


class AgnesService:
    """Client for Agnes Video Generator API."""

    def __init__(self, base_url: str = None):
        self.base_url = base_url or os.getenv("AGNES_BASE_URL", "http://localhost:8765")
        self.api_key = os.getenv("AGNES_API_KEY", "free")
        self.output_dir = "/home/jonathanh/proyectos/mis-redes-sociales/data/agnes"
        os.makedirs(self.output_dir, exist_ok=True)

    async def generate_video(
        self,
        prompt: str,
        mode: str = "t2v",
        duration: int = 5,
        width: int = 1080,
        height: int = 1920,
        reference_image: str = None,
    ) -> AgnesResult:
        """Generate a video using Agnes Video Generator."""
        try:
            import httpx

            payload = {
                "prompt": prompt,
                "mode": mode,
                "duration": duration,
                "video_width": width,
                "video_height": height,
            }

            if reference_image and mode == "i2v":
                image_url = await self._upload_image(reference_image)
                if image_url:
                    payload["image_url"] = image_url

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/tasks/simple",
                    json=payload,
                )

                if response.status_code != 200:
                    return AgnesResult(
                        success=False,
                        error=f"Failed to create task: {response.status_code} - {response.text[:200]}",
                    )

                data = response.json()
                task_id = data.get("task_id", "")

                if not task_id:
                    return AgnesResult(success=False, error="No task_id returned")

                return await self._poll_task(task_id)

        except Exception as e:
            logger.error(f"Agnes video generation failed: {e}")
            return AgnesResult(success=False, error=str(e))

    async def generate_image(
        self,
        prompt: str,
        width: int = 1080,
        height: int = 1920,
        reference_image: str = None,
    ) -> AgnesResult:
        """Generate an image using Agnes Image API.

        Uses form data (not JSON) as required by Agnes API.
        Valid sizes: 1024x1024, 768x1152, 1152x768, 768x1344, 1344x768, 1792x1024, 1024x1792
        """
        try:
            import httpx

            # Map width/height to valid Agnes size
            size = self._get_valid_size(width, height)

            data = {
                "prompt": prompt,
                "size": size,
            }

            if reference_image:
                data["negative_prompt"] = ""

            async with httpx.AsyncClient(timeout=120.0) as client:
                files = {}
                if reference_image and os.path.exists(reference_image):
                    files["reference_image"] = (
                        "reference.png",
                        open(reference_image, "rb"),
                        "image/png",
                    )

                response = await client.post(
                    f"{self.base_url}/api/image/generate",
                    data=data,
                    files=files if files else None,
                )

                if response.status_code == 400 and "API Key" in response.text:
                    # API key not configured in Agnes - use placeholder
                    return AgnesResult(
                        success=False,
                        error="Agnes API key not configured",
                    )

                if response.status_code == 401:
                    # Unauthorized - API key issue
                    return AgnesResult(
                        success=False,
                        error="Agnes API unauthorized - check key",
                    )

                if response.status_code != 200:
                    return AgnesResult(
                        success=False,
                        error=f"Failed to create image task: {response.status_code} - {response.text[:200]}",
                    )

                data = response.json()
                task_id = data.get("task_id", "")

                if not task_id:
                    return AgnesResult(success=False, error="No task_id returned")

                # Download the image
                return await self._download_image(task_id)

        except Exception as e:
            logger.error(f"Agnes image generation failed: {e}")
            return AgnesResult(success=False, error=str(e))

    def _get_valid_size(self, width: int, height: int) -> str:
        """Map width/height to valid Agnes size."""
        valid_sizes = [
            "1024x1024",
            "768x1152",
            "1152x768",
            "768x1344",
            "1344x768",
            "1792x1024",
            "1024x1792",
        ]

        # Find closest match
        for size in valid_sizes:
            w, h = map(int, size.split("x"))
            if width <= w and height <= h:
                return size

        return "1024x1024"  # Default

    async def _download_image(self, task_id: str) -> AgnesResult:
        """Download generated image from Agnes."""
        try:
            import httpx

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(f"{self.base_url}/api/image/{task_id}")

                if response.status_code == 200:
                    filename = f"agnes_img_{task_id}.png"
                    output_path = os.path.join(self.output_dir, filename)

                    with open(output_path, "wb") as f:
                        f.write(response.content)

                    return AgnesResult(
                        success=True,
                        output_path=output_path,
                        output_url=f"/agnes/{filename}",
                        task_id=task_id,
                    )

                return AgnesResult(
                    success=False,
                    error=f"Failed to download image: {response.status_code}",
                )

        except Exception as e:
            logger.error(f"Image download failed: {e}")
            return AgnesResult(success=False, error=str(e))

    async def generate_creative_video(
        self,
        idea: str,
        video_width: int = 1080,
        video_height: int = 1920,
    ) -> AgnesResult:
        """Generate a creative video with AI screenplay."""
        try:
            import httpx

            payload = {
                "idea": idea,
                "video_width": video_width,
                "video_height": video_height,
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/tasks/creative",
                    json=payload,
                )

                if response.status_code != 200:
                    return AgnesResult(
                        success=False,
                        error=f"Failed to create creative task: {response.status_code}",
                    )

                data = response.json()
                task_id = data.get("task_id", "")

                if not task_id:
                    return AgnesResult(success=False, error="No task_id returned")

                return await self._poll_task(task_id)

        except Exception as e:
            logger.error(f"Agnes creative generation failed: {e}")
            return AgnesResult(success=False, error=str(e))

    async def _poll_task(self, task_id: str, timeout: int = 600) -> AgnesResult:
        """Poll task status until completion."""
        import httpx

        start_time = time.time()
        poll_interval = 3  # seconds

        while time.time() - start_time < timeout:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.get(
                        f"{self.base_url}/api/tasks/{task_id}"
                    )

                    if response.status_code == 200:
                        data = response.json()
                        state = data.get("state", "")

                        if state == "completed":
                            output_path = data.get("output_path", "")
                            if output_path and os.path.exists(output_path):
                                ext = Path(output_path).suffix
                                filename = f"agnes_{task_id[:12]}{ext}"
                                dest_path = os.path.join(self.output_dir, filename)

                                import shutil
                                shutil.copy2(output_path, dest_path)

                                return AgnesResult(
                                    success=True,
                                    output_path=dest_path,
                                    output_url=f"/agnes/{filename}",
                                    task_id=task_id,
                                )

                        elif state == "failed":
                            return AgnesResult(
                                success=False,
                                task_id=task_id,
                                error=data.get("error", "Task failed"),
                            )

            except Exception as e:
                logger.warning(f"Poll error: {e}")

            time.sleep(poll_interval)

        return AgnesResult(
            success=False,
            task_id=task_id,
            error="Task timed out",
        )

    async def _upload_image(self, image_path: str) -> Optional[str]:
        """Upload an image and return its URL."""
        try:
            import httpx

            async with httpx.AsyncClient(timeout=30.0) as client:
                with open(image_path, "rb") as f:
                    files = {"file": f}
                    response = await client.post(
                        f"{self.base_url}/api/upload",
                        files=files,
                    )

                if response.status_code == 200:
                    data = response.json()
                    return data.get("url", "")

        except Exception as e:
            logger.error(f"Image upload failed: {e}")

        return None

    async def health_check(self) -> bool:
        """Check if Agnes is running."""
        try:
            import httpx

            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/health")
                return response.status_code == 200

        except Exception:
            return False


# Singleton
_service: Optional[AgnesService] = None


def get_agnes_service() -> AgnesService:
    """Get Agnes service singleton."""
    global _service
    if _service is None:
        _service = AgnesService()
    return _service
