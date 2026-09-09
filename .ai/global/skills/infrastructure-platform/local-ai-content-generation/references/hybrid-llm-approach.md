# Hybrid LLM + Templates Approach for Social Media Content

## Problem
Small local LLMs (1.5b-3b parameters) hallucinate when asked to generate complex structured JSON with enums, product descriptions, and image prompts. Common failures:
- "labiales para auto" instead of "labiales para labios"
- Enum descriptions instead of values: "auto-detect based on product type: high-quality..."
- Missing required fields in JSON
- Inconsistent output format

## Solution: Hybrid Approach
Split the work between deterministic code and LLM:

### Deterministic (Code) — Reliable, No Hallucination
- **Product classification**: Keyword matching against known categories
- **Sale type detection**: Regex patterns (2x1, %, "descuento", etc.)
- **Image prompt construction**: Templates per product category
- **Text overlay**: Regex extraction of prices/numbers
- **Color palettes**: Style-based lookup
- **Video script structure**: Template with timing

### LLM (Creative) — Only What Requires Creativity
- **Caption**: Short, persuasive text with emojis
- **Hashtags**: 5 relevant tags
- **CTA**: Call to action phrase

### Why This Works
- LLM only generates 3 simple string fields (caption, hashtags, cta)
- No enums, no complex structure, no product description
- Even 1.5b models handle this reliably
- Deterministic parts ensure correctness

## Implementation Pattern

```python
async def amplify(raw_idea: str) -> AmplifiedResult:
    # 1. Classify (deterministic)
    product_type = classify_product(raw_idea)  # keyword matching
    
    # 2. Build structured components (deterministic)
    image_prompt = build_image_prompt(raw_idea, product_type)
    sale_type = detect_sale_type(raw_idea)
    text_overlay = build_text_overlay(raw_idea)
    
    # 3. Get creative text (LLM)
    llm_result = await get_creative_text(raw_idea)
    
    # 4. Combine
    return AmplifiedResult(
        image_prompt=image_prompt,
        caption=llm_result.caption,
        hashtags=llm_result.hashtags,
        cta=llm_result.cta,
        sale_type=sale_type,
        text_overlay=text_overlay,
    )
```

## User Feedback That Led to This
User tested with "labiales nuevos" and got "labiales para auto" (hallucination). After switching to hybrid approach, product classification is always correct because it uses keyword matching, not LLM inference.

## When to Use
- Local LLM with < 7b parameters
- Product-specific content generation
- When correctness of product details matters
- Social media marketing content pipelines
