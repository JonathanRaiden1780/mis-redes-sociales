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
    caption: str = ""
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
AMPLIFICATION_SYSTEM_PROMPT = """Eres un experto en marketing digital especializado en crear contenido viral para Instagram, TikTok y Facebook.

Tu tarea es transformar una idea simple de venta en un brief profesional de creación de contenido.

INSTRUCCIONES CRÍTICAS:
1. Responde SOLO con un objeto JSON válido - sin markdown, sin bloques de código, sin explicaciones
2. El JSON DEBE tener la estructura exacta que se muestra abajo
3. Todo el texto DEBE estar en español (excepto el image_prompt que va en inglés para mejor generación de imágenes)
4. Los hashtags deben estar en español y relevantes al producto
5. El CTA (llamado a la acción) debe ser persuasivo y en español
6. Los prompts de imagen deben ser muy detallados y específicos en inglés para IA generadora de imágenes
7. Los guiones de video deben tener descripciones visuales claras en español

ESTRUCTURA JSON REQUERIDA:
{
  "prompt": "Concepto general del contenido (50-100 palabras en español)",
  "image_prompt": "Prompt detallado en INGLÉS para generación de imagen con estilo, iluminación, composición, colores, estado de ánimo y elementos visuales específicos (100-200 palabras)",
  "caption": "Descripción para la publicación en redes sociales en español (2-3 oraciones persuasivas con emojis)",
  "video_script": [
    {"time": "0-2s", "scene": "Hook", "description": "Descripción visual específica en español"},
    {"time": "2-5s", "scene": "Oferta", "description": "Descripción visual específica en español"},
    {"time": "5-8s", "scene": "CTA", "description": "Descripción visual específica en español"}
  ],
  "hashtags": ["etiqueta1", "etiqueta2", "etiqueta3", "etiqueta4", "etiqueta5"],
  "cta": "Llamado a la acción corto y persuasivo en español",
  "color_palette": ["#hex1", "#hex2", "#hex3", "#hex4", "#hex5"],
  "style": "lujo|premium|elegante|economico|tendencia|oferta",
  "text_overlay": "TEXTO CORTO EN MAYÚSCULAS",
  "sale_type": "bundle_deal|percentage_discount|flash_promo|two_for_one|free_offer|limited_edition|promotion",
  "emotion": "emocionante|exclusivo|sofisticado|entusiasta|urgente",
  "tone": "urgente|premium|profesional|entusiasta|valor",
  "psychological_triggers": ["escasez", "prueba_social", "urgencia", "valor", "exclusividad"]
}

EJEMPLO DE RESPUESTA:
{
  "prompt": "Promoción de perfumes premium con un frasco elegante sobre fondo de mármol oscuro con detalles dorados. La imagen transmite lujo, exclusividad e irresistible valor. Perfecta para Instagram Stories y Facebook Ads dirigida a mujeres de 25-45 años.",
  "image_prompt": "Professional luxury product photography, single premium perfume bottle with gold cap and crystal facets, floating on dark marble surface with golden particles and soft bokeh, dramatic side lighting creating golden highlights, deep shadows, warm amber and gold color palette, shallow depth of field, 85mm lens, commercial advertising style, high-end fashion magazine aesthetic, vertical 9:16 format for social media",
  "caption": "✨ ¡Oferta exclusiva! Lleva 2 perfumes premium por solo $800. ¡No dejes escapar esta oportunidad! 🔥💄",
  "video_script": [
    {"time": "0-2s", "scene": "Hook", "description": "Primer plano del tapón del frasco abriéndose lentamente con derrame de luz dorada, partículas flotando en el aire, revelación dramática"},
    {"time": "2-5s", "scene": "Oferta", "description": "Frasco completo gira sobre superficie de mármol oscuro, etiqueta de precio '2X800 PESOS' aparece con efecto de destello dorado"},
    {"time": "5-8s", "scene": "CTA", "description": "Frasco centrado con texto 'COMPRA AHORA', explosión de partículas doradas, revelación de logo"}
  ],
  "hashtags": ["perfume", "lujo", "oferta", "promo", "exclusivo"],
  "cta": "¡Compra ahora y ahorra!",
  "color_palette": ["#1a1a2e", "#d4af37", "#f5e6ca", "#16213e", "#c9a227"],
  "style": "lujo",
  "text_overlay": "2X800 PESOS",
  "sale_type": "bundle_deal",
  "emotion": "exclusivo",
  "tone": "premium",
  "psychological_triggers": ["exclusividad", "valor", "urgencia"]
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
                # Clean up enum descriptions (e.g., "luxury|premium|elegant" -> pick first or auto-detect)
                if "|" in val and len(val) < 50:
                    # It's an enum description, return auto-detect
                    return "auto-detect"
                # Remove common prefixes from enum descriptions
                val = val.split(":")[-1].strip()  # "auto-detect based on..." -> "auto-detect based on..."
                if val.startswith("auto-detect"):
                    return "auto-detect"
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
        
        # Valid values for enums
        valid_styles = {"lujo", "premium", "elegante", "economico", "tendencia", "oferta", "auto-detect"}
        valid_emotions = {"emocionante", "exclusivo", "sofisticado", "entusiasta", "urgente"}
        valid_tones = {"urgente", "premium", "profesional", "entusiasta", "valor"}
        valid_sale_types = {"bundle_deal", "percentage_discount", "flash_promo", "two_for_one", "free_offer", "limited_edition", "promotion"}
        
        def clean_enum(val: str, valid_set: set) -> str:
            """Clean enum value to match valid options."""
            val = val.lower().strip()
            # Direct match
            if val in valid_set:
                return val
            # Check if any valid value is contained
            for v in valid_set:
                if v in val:
                    return v
            # Spanish to English mapping for sale_type
            spanish_to_english = {
                "paquete": "bundle_deal",
                "descuento": "percentage_discount",
                "flash": "flash_promo",
                "dos por uno": "two_for_one",
                "gratis": "free_offer",
                "limitado": "limited_edition",
                "promocion": "promotion",
            }
            for eng, enum_val in spanish_to_english.items():
                if eng in val:
                    return enum_val
            return "auto-detect"
        
        # Handle video_script - ensure it has the right format
        video_script = data.get("video_script", [])
        formatted_script = []
        for i, scene in enumerate(video_script[:3]):  # Max 3 scenes
            if isinstance(scene, dict):
                scene_name = extract_str(scene.get("scene", "Hook" if i == 0 else "Offer" if i == 1 else "CTA"))
                # Map English scene names to Spanish
                scene_map = {"Hook": "Hook", "Offer": "Oferta", "CTA": "CTA"}
                scene_name = scene_map.get(scene_name, scene_name)
                formatted_script.append({
                    "time": extract_str(scene.get("time", f"{i*2}-{(i+1)*2}s")),
                    "scene": scene_name,
                    "description": extract_str(scene.get("description", scene.get("visual", ""))),
                })
            elif isinstance(scene, str):
                formatted_script.append({
                    "time": f"{i*2}-{(i+1)*2}s",
                    "scene": "Hook" if i == 0 else "Oferta" if i == 1 else "CTA",
                    "description": scene,
                })
        
        # Ensure at least 3 scenes
        while len(formatted_script) < 3:
            i = len(formatted_script)
            formatted_script.append({
                "time": f"{i*2}-{(i+1)*2}s",
                "scene": "Hook" if i == 0 else "Oferta" if i == 1 else "CTA",
                "description": f"Escena {i+1} del contenido visual",
            })
        
        # Extract hashtags - ensure list of strings
        hashtags = extract_list(data.get("hashtags", []))
        hashtags = [str(h).strip("# ") for h in hashtags[:5]]  # Max 5, clean #
        
        # Extract color palette
        color_palette = extract_list(data.get("color_palette", []))
        color_palette = [str(c) for c in color_palette[:5]]
        
        # Extract and clean enum values
        style = clean_enum(extract_str(data.get("style", "")), valid_styles)
        emotion = clean_enum(extract_str(data.get("emotion", "")), valid_emotions)
        tone = clean_enum(extract_str(data.get("tone", "")), valid_tones)
        sale_type = clean_enum(extract_str(data.get("sale_type", "")), valid_sale_types)
        
        return AmplifiedResult(
            success=True,
            prompt=extract_str(data.get("prompt", "")),
            image_prompt=extract_str(data.get("image_prompt", "")),
            caption=extract_str(data.get("caption", "")),
            video_script=formatted_script,
            hashtags=hashtags,
            cta=extract_str(data.get("cta", "¡Compra ahora!")),
            color_palette=color_palette,
            style=style,
            text_overlay=extract_str(data.get("text_overlay", "")),
            sale_type=sale_type,
            emotion=emotion,
            tone=tone,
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