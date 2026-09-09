# Hybrid LLM + Templates Pattern

## When Pure LLM Fails

Small local models (1.5-3b) on resource-constrained environments (NAS, 8GB RAM) often:
- Hallucinate product details (e.g., "labiales para auto" instead of "labiales para labios")
- Struggle with complex JSON structure requirements
- Timeout or disconnect on long prompts
- Return enum descriptions instead of values

## Solution: Hybrid Approach

Split the work:
1. **LLM handles creative text only** (caption, hashtags, CTA) - short, simple JSON
2. **Templates handle structured output** (image prompts, sale type detection, overlays)

### Architecture

```
User Idea → Product Classification → Template-based Image Prompt
                                    → LLM Creative Text (short prompt)
                                    → Rule-based Structuring (sale type, overlay, colors)
```

### Implementation

```python
# 1. Classify product
PRODUCT_KEYWORDS = {
    "perfume": ["perfume", "fragancia", "aroma", "colonía"],
    "labial": ["labial", "labiales", "lipstick", "pintalabios"],
    "zapato": ["zapato", "zapatos", "tenis", "sneakers"],
    # ...
}

# 2. Template-based image prompts (no LLM needed)
IMAGE_TEMPLATES = {
    "labial": "Professional beauty product photography, vibrant lipstick tube with gold cap...",
    "perfume": "Professional luxury product photography, premium perfume bottle...",
}

# 3. LLM only for creative copy (short system prompt)
SYSTEM_PROMPT = """Eres un copywriter. Responde SOLO un JSON válido:
{"caption":"texto con emojis","hashtags":["t1","t2","t3"],"cta":"acción"}"""
```

## Benefits

- **No hallucinations** on product details (templates are fixed)
- **Fast** (small LLM prompt = quick response)
- **Reliable structure** (rules, not LLM, determine format)
- **Works on 8GB RAM** (can use smallest model)

## Real-World Results

| Idea | Pure LLM (qwen2.5) | Hybrid |
|------|-------------------|--------|
| "labiales nuevos" | "labiales para auto" (hallucination) | Correct product + professional image prompt |
| "perfumes 2x800" | Basic text | Template perfume photography prompt |
| Response time | 15-30s | 2-5s |

## Integration with Image Generation

The hybrid pattern also applies to image/video generation:

1. **User uploads product image** → Enhance it (Pillow filters) instead of generating from scratch
2. **No reference image** → Generate from Pollinations.ai using template-based prompts
3. **Video generation** → Use Pillow + imageio for reliability (ffmpeg static builds lack drawtext)

### Architecture Diagram

```
User Idea + Optional Image
         │
         ▼
┌─────────────────────┐
│ Product Classifier  │──→ Keyword matching (labial, perfume, zapato)
└─────────┬───────────┘
          │
    ┌─────┴─────┐
    │           │
    ▼           ▼
 Has Image   No Image
    │           │
    ▼           │
┌──────────┐    │
│ Enhance  │    │
│ (Pillow) │    │
└────┬─────┘    │
     │          │
     └────┬─────┘
          │
          ▼
┌─────────────────────┐
│  LLM (short prompt) │──→ Caption, hashtags, CTA only
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│   Template Engine   │──→ Image prompt, sale type, colors, overlay
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│   Output Assembler  │──→ Final JSON response
└─────────────────────┘
```

## When to Use Pure LLM

- Model is 7b+ parameters
- Sufficient RAM (16GB+)
- Task requires creative reasoning beyond text generation
- User provides detailed context