"""LLM-powered prompt amplification using Ollama (local).

Uses a hybrid approach:
- LLM generates creative text (caption, hashtags, CTA, video script)
- Templates build professional image prompts based on product type
- Reference images are used directly for video generation
- This avoids hallucinations and ensures high-quality image generation
"""

import os
import json
import logging
import re
from dataclasses import dataclass, field
from typing import Optional

import httpx

logger = logging.getLogger(__name__)


@dataclass
class LLMConfig:
    """Configuration for LLM amplification."""
    base_url: str = "http://localhost:11537/v1"
    model: str = "llama3.2:latest"
    max_tokens: int = 600
    temperature: float = 0.7
    timeout: int = 120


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


# System prompt - includes product context
AMPLIFICATION_SYSTEM_PROMPT = """Eres un experto en marketing digital y copywriting para redes sociales en español.

Tu trabajo es crear contenido promocional para productos. Responde SOLO un JSON válido:

{"caption":"Texto para publicación con emojis","hashtags":["tag1","tag2","tag3","tag4","tag5"],"cta":"Llamado a la acción","prompt":"Descripción detallada del producto para generar imagen profesional"}

REGLAS:
- El producto que menciona el usuario es el producto CORRECTO - NO cambies el producto
- Si dice "labiales", son labiales para labios, NO para autos
- Si dice "zapatos", son zapatos para personas, NO para mascotas
- El prompt debe describir específicamente el producto mencionado
- Incluye detalles de estilo: iluminación, fondo, colores, composición

EJEMPLO para "labiales nuevos 2x1":
{"caption":"✨ ¡Nuevos labiales! Lleva 2 por el precio de 1. Tonos vibrantes con acabado mate que duran todo el día. ¡No te quedes sin el tuyo! 💄🔥","hashtags":["labiales","maquillaje","oferta","belleza","2x1"],"cta":"¡Compra ahora y luce radiante!","prompt":"Professional beauty product photography, vibrant lipstick tube with gold cap twisted up showing the matte bullet, floating on white marble surface with soft pink rose petals, diffused studio lighting, warm pink and gold palette, shallow depth of field, 85mm macro lens, cosmetic advertising, vertical 9:16"}"""


# Image prompt templates by product category (fallback if LLM fails)
IMAGE_TEMPLATES = {
    "perfume": "Professional luxury product photography, premium perfume bottle with elegant design, floating on dark marble surface with golden particles and soft bokeh, dramatic side lighting, warm amber and gold color palette, shallow depth of field, 85mm lens, high-end cosmetic advertising, vertical 9:16",
    "labial": "Professional beauty product photography, vibrant lipstick tube with gold cap, twisted up showing the bullet, on white marble surface with soft pink rose petals, diffused studio lighting, warm pink and gold palette, shallow depth of field, 85mm macro lens, cosmetic advertising, vertical 9:16",
    "zapato": "Professional footwear photography, stylish shoes on clean white platform, soft shadows, studio lighting, minimalist background with subtle texture, commercial product photography, 50mm lens, vertical 9:16",
    "ropa": "Professional fashion photography, elegant clothing item on minimalist background, soft natural lighting, fabric texture visible, high-end fashion catalog style, vertical 9:16",
    "tecnologia": "Professional product photography, modern tech device on clean dark surface, dramatic lighting with subtle reflections, sleek minimalist composition, tech advertising style, vertical 9:16",
    "comida": "Professional food photography, delicious dish beautifully plated, warm appetizing lighting, shallow depth of field, restaurant menu style, vertical 9:16",
    "default": "Professional product photography, the product elegantly displayed on clean background, studio lighting, commercial advertising style, high-end aesthetic, vertical 9:16"
}

# Color palettes by style
STYLE_PALETTES = {
    "lujo": ["#1a1a2e", "#d4af37", "#f5e6ca", "#16213e", "#c9a227"],
    "premium": ["#0d0d0d", "#2c2c2c", "#d4af37", "#f0e68c", "#1a1a1a"],
    "elegante": ["#2c3e50", "#4a6fa5", "#c9a96e", "#f5f0e8", "#1a1a2e"],
    "tendencia": ["#6c5ce7", "#a29bfe", "#fd79a8", "#00cec9", "#0984e3"],
    "oferta": ["#e74c3c", "#e67e22", "#f1c40f", "#2c3e50", "#1a1a1a"],
    "belleza": ["#be123c", "#fbbf24", "#f5e6ca", "#1a1a2e", "#f472b6"],
    "tecnologia": ["#0f0f23", "#1a1a2e", "#00d4ff", "#7c3aed", "#ffffff"],
}

# Product keywords for classification
PRODUCT_KEYWORDS = {
    "perfume": ["perfume", "fragancia", "aroma", "colonía", "esencia"],
    "labial": ["labial", "labiales", "lipstick", "pintalabios", "brillo"],
    "zapato": ["zapato", "zapatos", "tenis", "sneakers", "calzado", "botas"],
    "ropa": ["ropa", "camiseta", "pantalón", "vestido", "chaqueta", "jean"],
    "tecnologia": ["celular", "teléfono", "laptop", "computadora", "tablet", "tecnología"],
    "comida": ["comida", "restaurante", "alimento", "bebida", "postre", "desayuno"],
}


def classify_product(raw_idea: str) -> str:
    """Classify the product type from the raw idea."""
    idea_lower = raw_idea.lower()
    for product_type, keywords in PRODUCT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in idea_lower:
                return product_type
    return "default"


def build_image_prompt_from_context(raw_idea: str, product_type: str, reference_image: str | None = None) -> str:
    """Build image prompt using LLM context + template enhancement."""
    template = IMAGE_TEMPLATES.get(product_type, IMAGE_TEMPLATES["default"])
    
    # Extract offer details from raw idea
    idea_lower = raw_idea.lower()
    offer_hints = ""
    if "2x1" in idea_lower or "2 x 1" in idea_lower or "dos por uno" in idea_lower:
        offer_hints = " showcasing a buy-one-get-one offer"
    elif "descuento" in idea_lower or "%" in raw_idea:
        offer_hints = " with discount pricing visible"
    elif "oferta" in idea_lower or "promo" in idea_lower:
        offer_hints = " with promotional pricing"
    
    # If reference image exists, mention it
    ref_hint = ""
    if reference_image:
        ref_hint = ", product photography style matching reference image"
    
    return f"{template}{offer_hints}{ref_hint}, high quality, commercial advertising"


def detect_sale_type(raw_idea: str) -> str:
    """Detect sale type from the raw idea."""
    idea_lower = raw_idea.lower()
    if "2x1" in idea_lower or "2 x 1" in idea_lower or "dos por uno" in idea_lower:
        return "two_for_one"
    elif "%" in raw_idea or "porciento" in idea_lower:
        return "percentage_discount"
    elif "envío gratis" in idea_lower or "envio gratis" in idea_lower or "gratis" in idea_lower:
        return "free_offer"
    elif "flash" in idea_lower or "relámpago" in idea_lower:
        return "flash_promo"
    elif "limitado" in idea_lower or "limitada" in idea_lower or "edición limitada" in idea_lower:
        return "limited_edition"
    elif "2x" in raw_idea or "x" in raw_idea.lower():
        return "bundle_deal"
    return "promotion"


def build_text_overlay(raw_idea: str) -> str:
    """Extract or build text overlay from the raw idea."""
    # Try to find price patterns
    price_match = re.search(r'\$?\d+', raw_idea)
    
    idea_upper = raw_idea.upper()
    
    if "2X1" in idea_upper or "2 X 1" in idea_upper:
        return "2X1"
    elif "2X" in idea_upper:
        if price_match:
            return f"2X{price_match.group()}"
        return "2X1"
    elif "%" in raw_idea:
        discount_match = re.search(r'\d+%', raw_idea)
        if discount_match:
            return f"{discount_match.group()} OFF"
        return "OFERTA"
    elif price_match:
        return f"${price_match.group().replace('$', '')}"
    
    return "OFERTA"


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

    async def amplify(self, raw_idea: str, style_override: str = "", reference_image: str | None = None) -> AmplifiedResult:
        """Amplify a raw idea using LLM for creative text."""
        product_type = classify_product(raw_idea)
        
        # Get creative text from LLM
        llm_text = await self._get_creative_text(raw_idea)
        
        if not llm_text.success:
            # Fallback to rule-based
            caption = f"✨ ¡Gran oferta! {raw_idea}. ¡No dejes escapar esta oportunidad! 🔥"
            hashtags = [product_type, "oferta", "promo"]
            cta = "¡Compra ahora!"
            image_prompt = build_image_prompt_from_context(raw_idea, product_type, reference_image)
        else:
            caption = llm_text.caption
            hashtags = llm_text.hashtags
            cta = llm_text.cta
            # Use LLM-generated prompt if available, otherwise use template
            image_prompt = llm_text.prompt if llm_text.prompt else build_image_prompt_from_context(raw_idea, product_type, reference_image)
        
        # Build structured components
        sale_type = detect_sale_type(raw_idea)
        text_overlay = build_text_overlay(raw_idea)
        style = "belleza" if product_type in ("perfume", "labial") else "tendencia"
        color_palette = STYLE_PALETTES.get(style, STYLE_PALETTES["tendencia"])
        
        # Build video script based on product
        video_script = self._build_video_script(product_type, text_overlay, cta)
        
        return AmplifiedResult(
            success=True,
            prompt=raw_idea,
            image_prompt=image_prompt,
            caption=caption,
            video_script=video_script,
            hashtags=hashtags,
            cta=cta,
            color_palette=color_palette,
            style=style,
            text_overlay=text_overlay,
            sale_type=sale_type,
            emotion="emocionante",
            tone="urgente",
            psychological_triggers=["escasez", "urgencia"],
        )

    def _build_video_script(self, product_type: str, text_overlay: str, cta: str) -> list[dict]:
        """Build video script based on product type."""
        scripts = {
            "labial": [
                {"time": "0-2s", "scene": "Hook", "description": f"Primer plano del labial girando lentamente mostrando el color vibrante"},
                {"time": "2-5s", "scene": "Oferta", "description": f"Dos labiales alineados con texto '{text_overlay}' apareciendo con efecto dorado"},
                {"time": "5-8s", "scene": "CTA", "description": f"Modelo con labiales puestos sonriendo, texto '{cta}'"},
            ],
            "perfume": [
                {"time": "0-2s", "scene": "Hook", "description": f"Primer plano del tapón del frasco abriéndose con derrame de luz dorada"},
                {"time": "2-5s", "scene": "Oferta", "description": f"Frasco completo gira sobre superficie oscura, texto '{text_overlay}' con efecto sparkle"},
                {"time": "5-8s", "scene": "CTA", "description": f"Frasco centrado con texto '{cta}', partículas doradas"},
            ],
            "zapato": [
                {"time": "0-2s", "scene": "Hook", "description": "Primer plano del zapato girando mostrando diseño y textura"},
                {"time": "2-5s", "scene": "Oferta", "description": f"Zapatos alineados con texto '{text_overlay}' apareciendo"},
                {"time": "5-8s", "scene": "CTA", "description": f"Persona modelando los zapatos, texto '{cta}'"},
            ],
        }
        return scripts.get(product_type, [
            {"time": "0-2s", "scene": "Hook", "description": f"Primer plano del producto revelándose con iluminación dramática"},
            {"time": "2-5s", "scene": "Oferta", "description": f"Producto con texto '{text_overlay}' apareciendo con efecto visual"},
            {"time": "5-8s", "scene": "CTA", "description": f"Producto centrado con llamado a la acción '{cta}'"},
        ])

    async def _get_creative_text(self, raw_idea: str) -> AmplifiedResult:
        """Get creative text from LLM."""
        if not await self.is_available():
            return AmplifiedResult(success=False)
        
        messages = [
            {"role": "system", "content": AMPLIFICATION_SYSTEM_PROMPT},
            {"role": "user", "content": raw_idea},
        ]
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "stream": False,
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.config.timeout) as client:
                res = await client.post(
                    f"{self.config.base_url}/chat/completions",
                    json=payload,
                )
                res.raise_for_status()
                data = res.json()
                content = data["choices"][0]["message"]["content"]
                
                return self._parse_creative_response(content)
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            return AmplifiedResult(success=False, error=str(e))

    def _parse_creative_response(self, response: str) -> AmplifiedResult:
        """Parse LLM creative text response."""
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
        except json.JSONDecodeError:
            # Try to extract JSON from the response
            match = re.search(r'\{[^{}]*\}', clean)
            if match:
                try:
                    data = json.loads(match.group())
                except json.JSONDecodeError:
                    return AmplifiedResult(success=False, error="Invalid JSON")
            else:
                return AmplifiedResult(success=False, error="No JSON found")
        
        # Extract values
        caption = data.get("caption", "")
        cta = data.get("cta", "¡Compra ahora!")
        hashtags = data.get("hashtags", [])
        prompt = data.get("prompt", "")
        
        if isinstance(hashtags, str):
            hashtags = [hashtags]
        
        # Clean hashtags
        hashtags = [str(h).strip("# ") for h in hashtags[:5]]
        
        # Validate
        if len(caption) < 10:
            return AmplifiedResult(success=False, error="Caption too short")
        
        return AmplifiedResult(
            success=True,
            caption=caption,
            hashtags=hashtags,
            cta=cta,
            prompt=prompt,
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