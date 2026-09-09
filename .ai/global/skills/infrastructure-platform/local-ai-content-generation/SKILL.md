---
name: local-ai-content-generation
description: "Deploy local AI tools (Ollama, Agnes) with cloud fallback."
---

# Local AI Content Generation

Deploy and integrate local AI tools for content generation pipelines when cloud APIs are unavailable, too expensive, or when data sovereignty matters.

## When to Use

- Setting up local LLM for prompt amplification (Ollama)
- Deploying Agnes Video Generator locally (Python or Docker)
- Building fallback strategies when cloud APIs return 402/403
- Integrating local AI tools with existing content engines
- Troubleshooting local AI deployment issues

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Content Engine                         │
│  (FastAPI Backend / Express / etc.)                     │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
   ┌────┴────┐  ┌────┴────┐  ┌────┴────┐
   │ Ollama  │  │  Agnes  │  │  Cloud  │
   │ (LLM)   │  │ (Media) │  │  (API)  │
   │:11537   │  │ :8765   │  │ fallback│
   └─────────┘  └─────────┘  └─────────┘
   Prompt        Video/Image   Final fallback
   amplification generation    if local fails
```

## Ollama Local Setup

### Installation

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve
ollama pull qwen2.5-coder:1.5b
```

### Port Configuration

- Default: `11434`
- Hermes-managed: `11537`
- Verify: `curl http://localhost:PORT/api/tags`

### Model Selection

| Model | Size | Speed | Quality | Use Case |
|-------|------|-------|---------|----------|
| qwen2.5-coder:1.5b | 1.5B | Fast | Good | Structured JSON, prompts |
| llama3.2 | 3.2B | Medium | Better | General purpose |
| gemma4:12b | 12B | Slow | Best | Complex (may disconnect) |

## Agnes Video Generator

### Local Python Deployment

```bash
git clone --depth 1 https://github.com/lcy362/agnes-video-generator.git
cd agnes-source
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
echo "AGNES_API_KEY=your-key" > .env
.venv/bin/python server.py
# Runs on http://localhost:8765
```

### API Configuration

```bash
curl -s -X POST http://localhost:8765/api/config \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "api_key=YOUR_KEY"
```

### Models

| Type | Model | Description |
|------|-------|-------------|
| Text | agnes-2.0-flash | LLM for scripts |
| Image | agnes-image-2.1-flash | t2i, i2i |
| Video | agnes-video-v2.0 | t2v, i2v |

## Social Media Content Engine Patterns

### Language Strategy for Prompts
When generating content for Spanish-speaking markets:
- **Caption, hashtags, CTA, video script descriptions**: Spanish
- **Image generation prompt**: English (better results from AI image generators)
- **System prompt**: Spanish with explicit JSON structure example

### HYBRID APPROACH (CRITICAL FOR SMALL MODELS)
Small LLMs (1.5b-3b) hallucinate when asked to generate full JSON with structured enums. Use this hybrid pattern instead:

```python
# 1. Rule-based: classify product, detect offer type, build image prompt
product_type = classify_product(raw_idea)  # keyword matching
sale_type = detect_sale_type(raw_idea)     # regex patterns
image_prompt = build_image_prompt(raw_idea, product_type)  # templates
text_overlay = build_text_overlay(raw_idea)  # regex for prices

# 2. LLM only for creative text (caption, hashtags, CTA)
llm_result = await get_creative_text(raw_idea)  # simple JSON: {caption, hashtags, cta}

# 3. Combine
return AmplifiedResult(
    image_prompt=image_prompt,  # from template
    caption=llm_result.caption,  # from LLM
    hashtags=llm_result.hashtags,  # from LLM
    sale_type=sale_type,  # from regex
    ...
)
```

**Product Classification by Keywords** (avoids hallucination):
```python
PRODUCT_KEYWORDS = {
    "perfume": ["perfume", "fragancia", "aroma", "colonía"],
    "labial": ["labial", "labiales", "lipstick", "pintalabios"],
    "zapato": ["zapato", "zapatos", "tenis", "sneakers", "calzado"],
    "ropa": ["ropa", "camiseta", "pantalón", "vestido", "chaqueta"],
    "tecnologia": ["celular", "teléfono", "laptop", "computadora", "tablet"],
    "comida": ["comida", "restaurante", "alimento", "bebida", "postre"],
}
```

**Image Prompt Templates by Product** (avoids hallucination):
```python
IMAGE_TEMPLATES = {
    "perfume": "Professional luxury product photography, premium perfume bottle...",
    "labial": "Professional beauty product photography, vibrant lipstick tube...",
    "zapato": "Professional footwear photography, stylish shoes...",
    # ... etc
}
```

### LLM Enum Parsing (CRITICAL)
LLMs often return enum descriptions instead of values. Always clean:
```python
# Model returns: "auto-detect based on product type: high-quality..."
# Expected: "auto-detect"
if "|" in val and len(val) < 50:
    return "auto-detect"  # It's an enum description
val = val.split(":")[-1].strip()
if val.startswith("auto-detect"):
    return "auto-detect"

# Map Spanish to English for sale_types
spanish_map = {
    "paquete": "bundle_deal", "descuento": "percentage_discount",
    "flash": "flash_promo", "dos por uno": "two_for_one",
}
```

### Reference Image in Generation (CRITICAL)
When user uploads a product image via `/api/upload/image`, pass `reference_image` to generate endpoints:
- **Image generation**: Blend reference with AI-generated image (30% reference)
- **Video generation**: Use reference as BASE for animated video (not just blend)
- Always check `request.reference_image` or `request.reference_image` in API endpoints

### Video Animation Required
Static image videos are unacceptable. Always apply at least one animation:
- `zoom_in`: Subtle zoom from 1.0 to 1.3
- `zoom_out`: Zoom from 1.3 to 1.0
- `pan`: Ken Burns left-to-right pan
- `fade`: Fade in/out with scale

### Publication Preview Flow
Users need to see content BEFORE publishing:
1. Generate image → save locally, serve via static files
2. Build mockup per platform (Instagram 9:16, TikTok 9:16, Facebook 16:9, WhatsApp 1:1)
3. Show: image + text overlay + caption + hashtags
4. Provide "Regenerate" and "Publish" buttons
5. Never auto-publish — always require user confirmation

### Platform Format Reference
| Platform | Format | Aspect Ratio |
|----------|--------|--------------|
| Instagram Stories/Reels | 9:16 | 768x1152 |
| TikTok | 9:16 | 768x1152 |
| Facebook Feed | 16:9 | 1024x768 |
| WhatsApp | 1:1 | 1024x1024 |

## Fallback Strategy

```python
async def generate_content(prompt: str) -> str:
    # 1. Try local LLM
    try:
        result = await call_local_llm(prompt)
        if result:
            return result
    except Exception:
        pass
    
    # 2. Try cloud API
    try:
        result = await call_cloud_api(prompt)
        if result:
            return result
    except Exception:
        pass
    
    # 3. Rule-based fallback
    return rule_based_amplification(prompt)
```

## Common Pitfalls

### JSON Parsing from LLMs
Always clean markdown wrappers:
```python
clean = response.strip()
if clean.startswith("```json"):
    clean = clean[7:]
elif clean.startswith("```"):
    clean = clean[3:]
if clean.endswith("```"):
    clean = clean[:-3]
data = json.loads(clean.strip())
```

### Large Model Timeouts
`gemma4:12b` may disconnect on long prompts. Use `qwen2.5-coder:1.5b` for reliability`.

### GitHub Registry Access
Docker deployment requires PAT with `read:packages`. Local Python avoids this.

### Agnes API Content-Type (CRITICAL)
Agnes expects `multipart/form-data` (form-urlencoded), NOT `application/json`. Sending JSON returns 422:
```python
# WRONG - returns 422
response = await client.post("/api/image/generate", json={"prompt": "..."})

# CORRECT
response = await client.post("/api/image/generate", data={"prompt": "..."})
```

### Async in FastAPI Endpoints
When calling async LLM functions from FastAPI endpoints, use `await` directly. Do NOT use `asyncio.run()` or `ThreadPoolExecutor` inside async contexts — it causes event loop conflicts.

### Free Image Fallback (Pollinations.ai)
When Agnes API key is invalid/missing, use Pollinations.ai for free image generation:
```python
import httpx
url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=1152&nologo=true"
response = await client.get(url)
# Returns JPEG image directly, save to disk
```

### Reference Image Usage (CRITICAL)
When user uploads a product image, it MUST be used in generation:
- Pass `reference_image` field to generate endpoints
- Image generation: blend reference with generated (30% weight)
- Video generation: use reference as BASE for animated video
- Check `request.reference_image` in API handlers

### Video Animation (CRITICAL)
Static image videos are unacceptable. Always apply animations:
- `zoom_in` / `zoom_out`: scale 1.0→1.3 or 1.3→1.0
- `pan`: Ken Burns left-to-right
- `fade`: fade in/out
- Text overlay must animate (slide-up from bottom)

## References

- `references/agnes-api-guide.md` — Full Agnes API reference
- `references/ollama-hermes-config.md` — Hermes-specific Ollama setup
- `references/fallback-patterns.md` — Layered fallback strategies
- `references/pollinations-fallback.md` — Free image generation fallback
- `references/social-media-content-engine.md` — Social media content engine patterns (preview, video, upload)
- `references/hybrid-llm-approach.md` — Hybrid LLM + templates approach
- `references/react-content-patterns.md` — React patterns for content generation (loaders, state, video, upload feedback)