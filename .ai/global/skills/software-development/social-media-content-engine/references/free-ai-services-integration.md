# Free AI Services Integration Patterns

Patterns for integrating free-tier AI services with proper fallback chains, learned from the Mis Redes Sociales video pipeline (September 2026).

## Service Priority Chain

When building a pipeline that generates media, always implement a fallback chain so the system works even without API keys:

```
User Request → Primary Service → Fallback 1 → Fallback 2 → Placeholder
```

### Image Generation Chain
```
HuggingFace (SDXL/FLUX) → Local Stable Diffusion → Placeholder with text
```

### Video Generation Chain
```
Agnes Video API → HuggingFace Text-to-Video → Local ffmpeg with text → Static image + audio
```

### Script Enhancement Chain
```
Gemini 2.0 Flash → HuggingFace Mistral-7B → Ollama (local) → Raw script (no enhancement)
```

### Background Music Chain
```
HuggingFace MusicGen → Local pydub generator → No music
```

### TTS (Audio Narration)
```
Edge TTS (free, unlimited) — no fallback needed
```

## Implementation Pattern: Service with Fallback

Each service follows this pattern:

```python
class MyService:
    def __init__(self):
        self.primary_key = os.getenv("PRIMARY_API_KEY", "")
        self.fallback_url = os.getenv("FALLBACK_URL", "http://localhost:XXXX")

    async def generate(self, prompt: str) -> Result:
        # Try primary
        if self.primary_key:
            result = await self._try_primary(prompt)
            if result.success:
                return result
        
        # Try fallback
        result = await self._try_fallback(prompt)
        if result.success:
            return result
        
        # Final fallback: placeholder
        return self._create_placeholder(prompt)
```

## Free Service Quirks

### HuggingFace Inference API
- **Auth**: Bearer token in header
- **Rate limit**: 1000 requests/day
- **Response**: Binary image data (not JSON with URL)
- **Error handling**: Returns 503 when model is loading (wait and retry)
- **Valid sizes**: Must use specific dimensions (e.g., 1024x1024, 768x1152)

### Agnes Video Generator
- **Auth**: API key via `/api/config` POST or `.env` file
- **Format**: `multipart/form-data` for image generation (NOT JSON)
- **Task-based**: Create task → poll status → download result
- **Valid image sizes**: 1024x1024, 768x1152, 1152x768, 768x1344, 1344x768, 1792x1024, 1024x1792
- **Error**: Returns 400 with "API Key" message if key not configured locally

### Gemini 2.0 Flash
- **Auth**: API key as query parameter (`?key=XXX`)
- **Rate limit**: 15 req/min, 1500/day
- **Endpoint**: `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent`
- **Response**: JSON with `candidates[0].content.parts[0].text`

### Ollama (Local)
- **Auth**: None needed
- **Endpoint**: `http://localhost:11434/api/generate`
- **Format**: JSON with `model`, `prompt`, `stream: false`
- **Response**: JSON with `response` field

### Edge TTS (Azure Speech)
- **Auth**: None needed
- **Library**: `edge-tts` (Python async)
- **Voices**: 22 language groups, configurable
- **Output**: MP3 file
- **Duration**: Use ffprobe to get accurate duration (mutagen as fallback)

## Environment Setup Pattern

Always load `.env` with absolute path to avoid CWD issues:

```python
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)
```

## Error Handling Pattern

```python
async def generate_with_error_handling(prompt: str) -> Result:
    try:
        result = await service.generate(prompt)
        if result.success:
            return result
        logger.warning(f"Service failed: {result.error}")
    except httpx.ConnectError:
        logger.warning("No internet connection")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    
    return Result(success=False, error="All services failed")
```

## Placeholder Strategy

When all services fail, create a placeholder that still produces a usable output:

```python
def create_placeholder(topic: str, width: int, height: int) -> str:
    """Create a placeholder image with topic text."""
    from PIL import Image, ImageDraw, ImageFont
    
    img = Image.new("RGB", (width, height), "#1a1a2e")
    draw = ImageDraw.Draw(img)
    
    # Use default font if custom font not available
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
    except Exception:
        font = ImageFont.load_default()
    
    # Center text
    bbox = draw.textbbox((0, 0), topic, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    
    draw.text((x, y), topic, fill="white", font=font)
    
    output_path = f"data/images/placeholder_{hash(topic)}.png"
    img.save(output_path)
    return output_path
```

## Testing Free Services

When testing services that require network access:

```python
# Always wrap in try/except for network errors
try:
    result = await service.generate("test prompt")
    print(f"Success: {result.success}")
except httpx.ConnectError:
    print("Network unavailable - service will use fallback")
```

## Key Insight: Graceful Degradation

The pipeline should ALWAYS produce output, even if all AI services are unavailable. The minimum viable output is:
- Static placeholder image + TTS audio + subtitles = watchable video

This ensures the system is demonstrable and testable without API keys.
