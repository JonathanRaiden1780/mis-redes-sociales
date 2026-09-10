"""AI script enhancement using Gemini free tier and other free LLMs."""

import logging
import os
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class ScriptEnhancementResult:
    """Result of script enhancement."""
    success: bool
    enhanced_script: str = ""
    model_used: str = ""
    error: str = ""


class ScriptEnhancer:
    """Enhances video scripts using free AI models."""

    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.hf_api_key = os.getenv("HF_API_KEY", "")

    async def enhance(
        self,
        script: str,
        tone: str = "engaging",
        style: str = "social_media",
        max_duration: int = 60,
    ) -> ScriptEnhancementResult:
        """Enhance a video script using AI.

        Tries multiple free services in order:
        1. Gemini Free Tier (Google AI Studio)
        2. HuggingFace Inference API
        3. Ollama Local

        Args:
            script: Original script text
            tone: Desired tone (engaging, professional, casual)
            style: Script style (social_media, tutorial, storytelling)
            max_duration: Maximum video duration in seconds

        Returns:
            ScriptEnhancementResult with enhanced script
        """
        # Try Gemini first
        if self.gemini_api_key:
            result = await self._enhance_with_gemini(script, tone, style, max_duration)
            if result.success:
                return result

        # Try HuggingFace
        if self.hf_api_key:
            result = await self._enhance_with_huggingface(script, tone, style)
            if result.success:
                return result

        # Try Ollama
        result = await self._enhance_with_ollama(script, tone, style)
        if result.success:
            return result

        return ScriptEnhancementResult(
            success=False,
            error="No AI service available. Set GEMINI_API_KEY or ensure Ollama is running.",
        )

    async def _enhance_with_gemini(
        self,
        script: str,
        tone: str,
        style: str,
        max_duration: int,
    ) -> ScriptEnhancementResult:
        """Enhance script using Gemini free tier."""
        try:
            import httpx

            # Google AI Studio free tier API
            API_URL = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                "gemini-2.0-flash:generateContent"
            )

            prompt = self._build_prompt(script, tone, style, max_duration)

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{API_URL}?key={self.gemini_api_key}",
                    json={
                        "contents": [
                            {"parts": [{"text": prompt}]}
                        ],
                        "generationConfig": {
                            "temperature": 0.8,
                            "maxOutputTokens": 1024,
                        },
                    },
                )

            if response.status_code == 200:
                data = response.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return ScriptEnhancementResult(
                    success=True,
                    enhanced_script=text,
                    model_used="gemini-2.0-flash",
                )
            else:
                logger.warning(f"Gemini API error: {response.status_code}")
                return ScriptEnhancementResult(
                    success=False,
                    error=f"Gemini error: {response.status_code}",
                )

        except Exception as e:
            logger.warning(f"Gemini enhancement failed: {e}")
            return ScriptEnhancementResult(success=False, error=str(e))

    async def _enhance_with_huggingface(
        self,
        script: str,
        tone: str,
        style: str,
    ) -> ScriptEnhancementResult:
        """Enhance script using HuggingFace Inference API."""
        try:
            import httpx

            # Mistral-7B free inference API
            API_URL = (
                "https://api-inference.huggingface.co/models/"
                "mistralai/Mistral-7B-Instruct-v0.2"
            )

            prompt = self._build_prompt(script, tone, style, 60)

            headers = {"Authorization": f"Bearer {self.hf_api_key}"}

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    API_URL,
                    headers=headers,
                    json={
                        "inputs": prompt,
                        "parameters": {
                            "max_new_tokens": 512,
                            "temperature": 0.8,
                        },
                    },
                )

            if response.status_code == 200:
                data = response.json()
                text = data[0]["generated_text"]
                # Extract the actual response (remove prompt)
                if "[/INST]" in text:
                    text = text.split("[/INST]")[-1].strip()
                return ScriptEnhancementResult(
                    success=True,
                    enhanced_script=text,
                    model_used="mistral-7b",
                )
            else:
                return ScriptEnhancementResult(
                    success=False,
                    error=f"HF error: {response.status_code}",
                )

        except Exception as e:
            logger.warning(f"HF enhancement failed: {e}")
            return ScriptEnhancementResult(success=False, error=str(e))

    async def _enhance_with_ollama(
        self,
        script: str,
        tone: str,
        style: str,
    ) -> ScriptEnhancementResult:
        """Enhance script using local Ollama."""
        try:
            import httpx

            ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

            prompt = self._build_prompt(script, tone, style, 60)

            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{ollama_url}/api/generate",
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.8,
                            "max_tokens": 1024,
                        },
                    },
                )

            if response.status_code == 200:
                data = response.json()
                text = data.get("response", "")
                return ScriptEnhancementResult(
                    success=True,
                    enhanced_script=text,
                    model_used=f"ollama-{model}",
                )
            else:
                return ScriptEnhancementResult(
                    success=False,
                    error=f"Ollama error: {response.status_code}",
                )

        except Exception as e:
            logger.warning(f"Ollama enhancement failed: {e}")
            return ScriptEnhancementResult(success=False, error=str(e))

    def _build_prompt(
        self,
        script: str,
        tone: str,
        style: str,
        max_duration: int,
    ) -> str:
        """Build enhancement prompt."""
        return f"""You are a professional social media video script writer. Enhance the following script to be more engaging and dynamic.

Original script:
"{script}"

Requirements:
- Tone: {tone}
- Style: {style}
- Target duration: {max_duration} seconds (approximately {max_duration * 2.5} words for Spanish)
- Make it more engaging with hooks, transitions, and a strong call-to-action
- Add natural pauses and emphasis points
- Include visual cues in brackets [like this]
- Keep the core message intact
- Return ONLY the enhanced script, no explanations

Enhanced script:"""

    async def generate_script_from_topic(
        self,
        topic: str,
        tone: str = "engaging",
        style: str = "social_media",
        duration: int = 30,
    ) -> ScriptEnhancementResult:
        """Generate a complete video script from a topic."""
        return await self.enhance(
            script=f"Write a video about: {topic}",
            tone=tone,
            style=style,
            max_duration=duration,
        )

    def get_available_models(self) -> dict:
        """Get list of available AI models."""
        models = {}

        if self.gemini_api_key:
            models["gemini"] = {
                "name": "Gemini 2.0 Flash",
                "free": True,
                "limit": "15 requests/minute, 1500/day",
            }

        if self.hf_api_key:
            models["mistral"] = {
                "name": "Mistral 7B",
                "free": True,
                "limit": "1000 requests/day",
            }

        # Check if Ollama is running
        try:
            import httpx
            response = httpx.get(
                f"{os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')}/api/tags",
                timeout=5,
            )
            if response.status_code == 200:
                models["ollama"] = {
                    "name": "Ollama (local)",
                    "free": True,
                    "limit": "Unlimited",
                }
        except Exception:
            pass

        return models


# Singleton
_enhancer: Optional[ScriptEnhancer] = None


def get_script_enhancer() -> ScriptEnhancer:
    """Get script enhancer singleton."""
    global _enhancer
    if _enhancer is None:
        _enhancer = ScriptEnhancer()
    return _enhancer
