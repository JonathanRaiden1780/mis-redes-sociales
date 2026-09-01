"""LLM-powered prompt amplification using Ollama (local)."""

import os
import json
import logging
from dataclasses import dataclass, field
from typing import Optional

import httpx

logger = logging.getLogger(__name__)


@dataclass
class LLMConfig:
    """Configuration for LLM amplification."""
    base_url: str = "http://localhost:11537/v1"
    model: str = "qwen2.5-coder:1.5b"
    max_tokens: int = 2048
    temperature: float = 0.8
    timeout: int = 60


@dataclass
class AmplifiedResult:
    """Result from LLM amplification."""
    success: bool
    prompt: str = ""
    image_prompt: str = ""
    video_script: list[dict] = field(default_factory=list)
    hashtags: list[str] = field(default_factory=list)
    cta: str = ""
    color_palette: list[str] = field(default_factory=list)
    style: str = ""
    text_overlay: str = ""
    sale_type: str = ""
    emotion: str = ""
    tone: str = ""
    psychological_triggers: list[str] = field(default_factory=list)
    raw_response: str = ""
    error: str = ""


# System prompt for the amplification task - very explicit about format
AMPLIFICATION_SYSTEM_PROMPT = """You are a professional social media marketing expert specializing in creating viral promotional content for Instagram, TikTok, and Facebook.

Your task is to transform a simple sales idea into a comprehensive, professional content creation brief.

CRITICAL INSTRUCTIONS:
1. Respond ONLY with a valid JSON object - no markdown, no code blocks, no explanations
2. The JSON MUST have the exact structure shown below
3. All text MUST be in English (except hashtags which can include Spanish)
4. Image prompts must be highly detailed and specific for AI image generation
5. Video scripts must have clear visual descriptions for each scene

REQUIRED JSON STRUCTURE:
{
  "prompt": "Detailed overall content concept (50-100 words)",
  "image_prompt": "Highly detailed image generation prompt with style, lighting, composition, colors, mood, and specific visual elements (100-200 words)",
  "video_script": [
    {"time": "0-2s", "scene": "Hook", "description": "Specific visual description"},
    {"time": "2-5s", "scene": "Offer", "description": "Specific visual description"},
    {"time": "5-8s", "scene": "CTA", "description": "Specific visual description"}
  ],
  "hashtags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "cta": "Short, compelling call to action",
  "color_palette": ["#hex1", "#hex2", "#hex3", "#hex4", "#hex5"],
  "style": "luxury|premium|elegant|budget|trending|hot",
  "text_overlay": "SHORT TEXT IN CAPS",
  "sale_type": "bundle_deal|percentage_discount|flash_promo|two_for_one|free_offer|limited_edition|promotion",
  "emotion": "exciting|exclusive|sophisticated|enthusiastic|urgent",
  "tone": "urgent|premium|professional|enthusiastic|value",
  "psychological_triggers": ["scarcity", "social_proof", "urgency", "value", "exclusivity"]
}

EXAMPLE RESPONSE:
{
  "prompt": "A premium perfume promotion featuring an elegant bottle with golden accents on a dark marble background. The image conveys luxury, exclusivity, and irresistible value. Perfect for Instagram Stories and Facebook Ads targeting women aged 25-45.",
  "image_prompt": "Professional luxury product photography, single premium perfume bottle with gold cap and crystal facets, floating on dark marble surface with golden particles and soft bokeh, dramatic side lighting creating golden highlights, deep shadows, warm amber and gold color palette, shallow depth of field, 85mm lens, commercial advertising style, high-end fashion magazine aesthetic, vertical 9:16 format for social media",
  "video_script": [
    {"time": "0-2s", "scene": "Hook", "description": "Close-up of perfume bottle cap slowly opening with golden light spill, particles floating in air, dramatic reveal"},
    {"time": "2-5s", "scene": "Offer", "description": "Full bottle rotates on dark marble surface, price tag '2X800 PESOS' animates in with golden sparkle effect"},
    {"time": "5-8s", "scene": "CTA", "description": "Bottle center frame with 'COMPRA AHORA' text overlay, golden particles burst, logo reveal"}
  ],
  "hashtags": ["perfume", "luxury", "oferta", "promo", "exclusive"],
  "cta": "¡Compra ahora y ahorra!",
  "color_palette": ["#1a1a2e", "#d4af37", "#f5e6ca", "#16213e", "#c9a227"],
  "style": "luxury",
  "text_overlay": "2X800 PESOS",
  "sale_type": "bundle_deal",
  "emotion": "exclusive",
  "tone": "premium",
  "psychological_triggers": ["exclusivity", "value", "urgency"]
}"""


class LLMPromptAmplifier:
    """Amplify prompts using LLM (Ollama local)."""

    def __init__(self, config: LLMConfig | None = None) -> None:
        self.config = config or LLMConfig()
        self._available: bool | None = None

    async def is_available(self) -> bool:
        """Check if LLM is available."""
        if self._available is not None:
            return self._available
        
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                res = await client.get(f"{self.config.base_url}/models")
                self._available = res.status_code == 200
        except Exception:
            self._available = False
        
        return self._available

    async def amplify(self, raw_idea: str, style_override: str = "") -> AmplifiedResult:
        """Amplify a raw idea using LLM."""
        if not await self.is_available():
            return AmplifiedResult(success=False, error="LLM not available")
        
        try:
            response = await self._call_llm(raw_idea, style_override)
            return self._parse_response(response)
        except Exception as e:
            logger.error(f"LLM amplification failed: {e}")
            return AmplifiedResult(success=False, error=str(e))

    async def _call_llm(self, raw_idea: str, style_override: str) -> str:
        """Call the LLM API."""
        messages = [
            {"role": "system", "content": AMPLIFICATION_SYSTEM_PROMPT},
            {"role": "user", "content": f"Sales idea: {raw_idea}\nPreferred style: {style_override or 'auto-detect based on product type'}"},
        ]
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "stream": False,
        }
        
        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            res = await client.post(
                f"{self.config.base_url}/chat/completions",
                json=payload,
            )
            res.raise_for_status()
            data = res.json()
            return data["choices"][0]["message"]["content"]

    def _parse_response(self, response: str) -> AmplifiedResult:
        """Parse LLM JSON response with flexible format handling."""
        # Clean response
        clean = response.strip()
        
        # Remove markdown code blocks
        if clean.startswith("```json"):
            clean = clean[7:]
        elif clean.startswith("```"):
            clean = clean[3:]
        if clean.endswith("```"):
            clean = clean[:-3]
        clean = clean.strip()
        
        try:
            data = json.loads(clean)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response: {e}")
            return AmplifiedResult(success=False, error=f"Invalid JSON: {e}", raw_response=response)
        
        # Extract values with flexible handling
        def extract_str(val) -> str:
            if isinstance(val, str):
                return val
            if isinstance(val, dict):
                return val.get("text", val.get("type", str(val)))
            return str(val)
        
        def extract_list(val) -> list:
            if isinstance(val, list):
                return val
            if isinstance(val, str):
                return [val]
            return []
        
        # Handle video_script - ensure it has the right format
        video_script = data.get("video_script", [])
        formatted_script = []
        for i, scene in enumerate(video_script[:3]):  # Max 3 scenes
            if isinstance(scene, dict):
                formatted_script.append({
                    "time": extract_str(scene.get("time", f"{i*2}-{(i+1)*2}s")),
                    "scene": extract_str(scene.get("scene", "Hook" if i == 0 else "Offer" if i == 1 else "CTA")),
                    "description": extract_str(scene.get("description", scene.get("visual", ""))),
                })
            elif isinstance(scene, str):
                formatted_script.append({
                    "time": f"{i*2}-{(i+1)*2}s",
                    "scene": "Hook" if i == 0 else "Offer" if i == 1 else "CTA",
                    "description": scene,
                })
        
        # Ensure at least 3 scenes
        while len(formatted_script) < 3:
            i = len(formatted_script)
            formatted_script.append({
                "time": f"{i*2}-{(i+1)*2}s",
                "scene": "Hook" if i == 0 else "Offer" if i == 1 else "CTA",
                "description": f"Scene {i+1} visual content",
            })
        
        # Extract hashtags - ensure list of strings
        hashtags = extract_list(data.get("hashtags", []))
        hashtags = [str(h).strip("# ") for h in hashtags[:5]]  # Max 5, clean #
        
        # Extract color palette
        color_palette = extract_list(data.get("color_palette", []))
        color_palette = [str(c) for c in color_palette[:5]]
        
        return AmplifiedResult(
            success=True,
            prompt=extract_str(data.get("prompt", "")),
            image_prompt=extract_str(data.get("image_prompt", "")),
            video_script=formatted_script,
            hashtags=hashtags,
            cta=extract_str(data.get("cta", "Buy now!")),
            color_palette=color_palette,
            style=extract_str(data.get("style", "auto-detect")),
            text_overlay=extract_str(data.get("text_overlay", "")),
            sale_type=extract_str(data.get("sale_type", "")),
            emotion=extract_str(data.get("emotion", "")),
            tone=extract_str(data.get("tone", "")),
            psychological_triggers=extract_list(data.get("psychological_triggers", [])),
            raw_response=response,
        )


# Singleton instance
_amplifier: LLMPromptAmplifier | None = None


def get_amplifier() -> LLMPromptAmplifier:
    """Get the singleton amplifier instance."""
    global _amplifier
    if _amplifier is None:
        _amplifier = LLMPromptAmplifier()
    return _amplifier