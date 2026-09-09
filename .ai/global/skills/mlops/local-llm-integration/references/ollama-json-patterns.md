# Ollama JSON Output Patterns

## Common Issues and Solutions

### 1. Markdown Code Blocks

**Problem**: LLM wraps JSON in ```json ... ```

**Solution**:
```python
clean = response.strip()
if clean.startswith("```json"):
    clean = clean[7:]
elif clean.startswith("```"):
    clean = clean[3:]
if clean.endswith("```"):
    clean = clean[:-3]
clean = clean.strip()
```

### 2. Nested Objects Instead of Flat Values

**Problem**: LLM returns `{"cta": {"text": "Buy now!"}}` instead of `"cta": "Buy now!"`

**Solution**:
```python
def extract_str(val) -> str:
    if isinstance(val, str):
        return val
    if isinstance(val, dict):
        return val.get("text", val.get("type", str(val)))
    return str(val)
```

### 3. Missing Required Fields

**Problem**: LLM omits some keys from the schema

**Solution**: Always provide defaults:
```python
data.get("field", "default_value")
```

### 4. Wrong Array Length

**Problem**: LLM returns 4 items when you asked for 3

**Solution**: Truncate or pad:
```python
items = data.get("items", [])[:3]  # Take first 3
while len(items) < 3:
    items.append(default_value)
```

## System Prompt Templates

### For Structured Marketing Content

```
Respond ONLY with a valid JSON object. No markdown, no code blocks, no explanations.

The JSON MUST have these exact keys:
- "prompt": string (detailed image generation prompt in English)
- "image_prompt": string (specific image prompt with style, lighting, composition)
- "video_script": array of 3 objects with "time", "scene", "description"
- "hashtags": array of strings
- "cta": string (short call to action)
- "color_palette": array of 5 hex color strings like "#FF5733"
- "style": string (one of: luxury, premium, elegant, budget, trending, hot)
- "text_overlay": string (short text in CAPS)
- "sale_type": string (one of: bundle_deal, percentage_discount, flash_promo, two_for_one, free_offer, limited_edition, promotion)
- "emotion": string (one of: exciting, exclusive, sophisticated, enthusiastic, urgent)
- "tone": string (one of: urgent, premium, professional, enthusiastic, value)
- "psychological_triggers": array of strings (from: scarcity, social_proof, urgency, value, exclusivity)

Example response:
{
  "prompt": "A luxury perfume bottle with golden accents...",
  "image_prompt": "Professional product photography, luxury perfume bottle...",
  "video_script": [
    {"time": "0-2s", "scene": "Hook", "description": "..."},
    {"time": "2-5s", "scene": "Offer", "description": "..."},
    {"time": "5-8s", "scene": "CTA", "description": "..."}
  ],
  "hashtags": ["perfume", "luxury", "oferta"],
  "cta": "Buy now!",
  "color_palette": ["#1a1a2e", "#e2b714", "#f5e6ca", "#16213e", "#c9a227"],
  "style": "luxury",
  "text_overlay": "2X800 PESOS",
  "sale_type": "bundle_deal",
  "emotion": "exciting",
  "tone": "urgent",
  "psychological_triggers": ["urgency", "value"]
}
```

## Model Recommendations

| Model | Size | Speed | JSON Quality | RAM |
|-------|------|-------|--------------|-----|
| qwen2.5-coder:1.5b | 1.5B | Fast | Good | ~2GB |
| llama3.2:3b | 3B | Medium | Better | ~4GB |
| gemma4:12b | 12B | Slow | Best | ~8GB |

**Recommendation**: Use `qwen2.5-coder:1.5b` for structured output tasks — fast, small, and produces valid JSON reliably.