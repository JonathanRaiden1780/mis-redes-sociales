---
name: local-llm-integration
description: "Use Ollama for JSON output with fallbacks."
---

# Local LLM Integration

## Overview

Integrate local LLMs via Ollama for structured output generation with robust fallback patterns. Covers setup, prompt engineering for JSON output, response parsing, and async integration in sync contexts.

## When to Use

- Generating structured content (JSON) from local LLMs
- Building fallback chains when cloud APIs are unavailable
- Running inference on resource-constrained environments (NAS, edge)
- Need deterministic, parseable output from LLMs

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  amplify() / generate() / any_llm_call()            │   │
│  └─────────────────────┬───────────────────────────────┘   │
│                        │                                    │
│  ┌─────────────────────┴───────────────────────────────┐   │
│  │           LLM Service (with Fallback)                │   │
│  │  1. Try Local LLM (Ollama)                          │   │
│  │  2. Fallback to rule-based / cached                 │   │
│  └─────────────────────┬───────────────────────────────┘   │
│                        │                                    │
│  ┌─────────────────────┴───────────────────────────────┐   │
│  │           Response Parser                            │   │
│  │  - Strip markdown code blocks                       │   │
│  │  - Handle nested objects                            │   │
│  │  - Validate required fields                         │   │
│  │  - Fill defaults for missing keys                   │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Ollama Setup

### Installation

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull models
ollama pull qwen2.5-coder:1.5b    # Fast, good for structured output
ollama pull llama3.2:latest       # General purpose
ollama pull gemma4:12b            # Higher quality, slower

# Start server (default port 11434, custom 11537 in some setups)
ollama serve
```

### Docker (NAS Deployment)

```bash
docker run -d \
  --name ollama \
  -p 11537:11434 \
  -v ollama_data:/root/.ollama \
  --memory=8g \
  --cpus=4 \
  ollama/ollama:latest
```

## Structured Output Generation

### System Prompt Engineering

CRITICAL: Be explicit about JSON format and prohibit markdown:

```
Respond ONLY with a valid JSON object. No markdown, no code blocks, no explanations.

The JSON MUST have these exact keys:
- "field_name": type (description)
- "array_field": array of strings
- "nested_object": object with "key": value

Example response:
{"key": "value", "array": ["a", "b"]}
```

### Response Parsing

LLMs often wrap JSON in markdown code blocks. Always clean:

```python
def parse_llm_json(response: str) -> dict:
    clean = response.strip()
    
    # Remove markdown code blocks
    if clean.startswith("```json"):
        clean = clean[7:]
    elif clean.startswith("```"):
        clean = clean[3:]
    if clean.endswith("```"):
        clean = clean[:-3]
    clean = clean.strip()
    
    return json.loads(clean)
```

### Handling Nested Objects

LLMs may return nested objects where flat values are expected:

```python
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
```

## Async Integration in Sync Contexts

When calling async LLM functions from sync code (e.g., FastAPI sync endpoints):

```python
import concurrent.futures
import asyncio

def call_llm_sync(prompt: str) -> dict:
    """Call async LLM function from sync context."""
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future = executor.submit(
            lambda: asyncio.run(llm_call(prompt))
        )
        return future.result(timeout=30)
```

## Fallback Chain Pattern

```python
def generate_with_fallback(primary_fn, fallback_fn, *args):
    """Try primary function, fall back on failure."""
    try:
        result = primary_fn(*args)
        if result and result.get("success"):
            return result
    except Exception as e:
        logging.warning(f"Primary failed: {e}")
    return fallback_fn(*args)
```

## Resource Constraints (NAS/Edge)

| Model | RAM Usage | CPU | Quality | Speed |
|-------|-----------|-----|---------|-------|
| qwen2.5-coder:1.5b | ~2GB | Low | Good | Fast |
| llama3.2:3b | ~4GB | Medium | Better | Medium |
| gemma4:12b | ~8GB | High | Best | Slow |

### Docker Resource Limits

```bash
docker run -d \
  --memory=6g \
  --cpus=4 \
  ollama/ollama:latest
```

## Common Pitfalls

1. **Wrong port**: Ollama default is 11434, but custom installs may use 11537
2. **Markdown wrappers**: Always strip ```json and ``` from responses
3. **Event loop errors**: Use ThreadPoolExecutor for async-in-sync, not `asyncio.get_event_loop()`
4. **Missing dotenv**: Install `python-dotenv` and call `load_dotenv()` before reading env vars
5. **Model too large**: Start with 1.5b-3b models for structured output tasks
6. **Small model hallucinations**: Models under 7b parameters (qwen2.5:1.5b, llama3.2:3b) frequently hallucinate product details — e.g., "labiales para auto" when user said "labiales". Use the **Hybrid LLM + Templates** pattern below for content generation tasks
7. **Long prompts on small models**: Keep system prompts under 200 words for 1.5-3b models; they lose track of instructions in long prompts
8. **ffmpeg drawtext filter**: Some ffmpeg builds (especially static binaries from imageio-ffmpeg) lack the `drawtext` filter. Use **Pillow + imageio** as fallback for video generation with text overlays

## Hybrid LLM + Templates Pattern (Recommended for Content Generation)

When using small local models (<7b) for content generation, split the work:

- **Templates handle structured output**: image prompts, sale type detection, color palettes, text overlays
- **LLM handles creative text only**: captions, hashtags, CTAs (short system prompt, simple JSON)
- **Rules handle classification**: keyword matching for product types

This avoids hallucinations while still leveraging LLM creativity. See `references/hybrid-llm-templates.md` for full implementation.

## References

- `references/ollama-json-patterns.md` — Common JSON output patterns and parsing recipes
- `references/nas-resource-guide.md` — Resource allocation guide for NAS deployments