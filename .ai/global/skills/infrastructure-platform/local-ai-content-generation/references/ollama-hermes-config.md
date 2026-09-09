# Ollama Configuration for Hermes/Content Engine

## Ports

| Setup | Port | URL |
|-------|------|-----|
| Default Ollama | 11434 | http://localhost:11434/v1 |
| Hermes-managed | 11537 | http://localhost:11537/v1 |

## Verify Installation

```bash
# Check which port Ollama is using
curl http://localhost:11434/api/tags    # Default
curl http://localhost:11537/api/tags    # Hermes-managed
```

## Recommended Models

```bash
# Fast, reliable for structured output
ollama pull qwen2.5-coder:1.5b

# Alternative options
ollama pull llama3.2              # Balanced
ollama pull gemma4:12b            # Capable but slower
```

## Integration Example

```python
import httpx
import json

async def amplify_with_ollama(raw_idea: str, system_prompt: str) -> dict:
    """Call Ollama for structured JSON output."""
    async with httpx.AsyncClient(timeout=60) as client:
        res = await client.post(
            "http://localhost:11537/v1/chat/completions",
            json={
                "model": "qwen2.5-coder:1.5b",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": raw_idea}
                ],
                "max_tokens": 1024,
                "temperature": 0.7,
                "stream": False
            }
        )
        content = res.json()["choices"][0]["message"]["content"]
        
        # Clean markdown wrappers
        clean = content.strip()
        if clean.startswith("```json"):
            clean = clean[7:]
        elif clean.startswith("```"):
            clean = clean[3:]
        if clean.endswith("```"):
            clean = clean[:-3]
        
        return json.loads(clean.strip())
```

## Pitfalls

| Issue | Cause | Solution |
|-------|-------|----------|
| RemoteProtocolError | Large model timeout | Use qwen2.5-coder:1.5b |
| Connection refused | Wrong port | Check 11434 vs 11537 |
| Invalid JSON | Markdown in response | Always clean wrappers |
| Event loop error | Async in sync context | Use ThreadPoolExecutor |