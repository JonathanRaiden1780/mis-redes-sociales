# Layered Fallback Patterns for AI Content Generation

## Pattern: Try Local → Cloud → Rule-Based

```python
import logging
import asyncio
from typing import Optional

logger = logging.getLogger(__name__)

async def generate_with_fallback(
    prompt: str,
    system_prompt: str = "",
) -> dict:
    """Generate content with layered fallback strategy.
    
    Priority:
    1. Local LLM (Ollama) - free, private
    2. Cloud API (paid) - more capable
    3. Rule-based fallback - always works
    """
    
    # === 1. Try Local LLM ===
    try:
        result = await _try_local_llm(prompt, system_prompt)
        if result and _is_valid(result):
            logger.info("Generated via local LLM")
            return {"source": "local_llm", "data": result}
    except Exception as e:
        logger.warning(f"Local LLM failed: {e}")
    
    # === 2. Try Cloud API ===
    try:
        result = await _try_cloud_api(prompt, system_prompt)
        if result and _is_valid(result):
            logger.info("Generated via cloud API")
            return {"source": "cloud_api", "data": result}
    except Exception as e:
        logger.warning(f"Cloud API failed: {e}")
    
    # === 3. Rule-Based Fallback ===
    logger.info("Using rule-based fallback")
    result = _rule_based_fallback(prompt)
    return {"source": "fallback", "data": result}


async def _try_local_llm(prompt: str, system_prompt: str) -> Optional[dict]:
    """Try Ollama local LLM."""
    import httpx
    import json
    
    async with httpx.AsyncClient(timeout=30) as client:
        res = await client.post(
            "http://localhost:11537/v1/chat/completions",
            json={
                "model": "qwen2.5-coder:1.5b",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 512,
                "temperature": 0.7,
                "stream": False
            }
        )
        content = res.json()["choices"][0]["message"]["content"]
        
        # Clean markdown
        clean = content.strip()
        if clean.startswith("```json"):
            clean = clean[7:]
        elif clean.startswith("```"):
            clean = clean[3:]
        if clean.endswith("```"):
            clean = clean[:-3]
        
        return json.loads(clean.strip())


async def _try_cloud_api(prompt: str, system_prompt: str) -> Optional[dict]:
    """Try cloud API (e.g., OpenAI, Anthropic)."""
    # Implementation depends on your cloud provider
    # Return None to trigger fallback
    return None


def _rule_based_fallback(prompt: str) -> dict:
    """Rule-based fallback when all APIs fail."""
    # Extract keywords, apply templates
    return {
        "prompt": prompt,
        "hashtags": ["promo", "oferta"],
        "cta": "Contacta para más info",
        "style": "professional",
        "text_overlay": prompt[:30].upper(),
        "fallback": True
    }


def _is_valid(result: dict) -> bool:
    """Validate generated result has required fields."""
    required = ["prompt", "hashtags", "cta"]
    return all(field in result for field in required)
```

## Pattern: Image Generation Fallback

```python
async def generate_image_with_fallback(prompt: str) -> str:
    """Generate image with fallback to placeholder."""
    
    # Try 1: Local Agnes
    try:
        result = await _try_agnes_image(prompt)
        if result:
            return result
    except Exception:
        pass
    
    # Try 2: Cloud image API
    try:
        result = await _try_cloud_image(prompt)
        if result:
            return result
    except Exception:
        pass
    
    # Fallback: Return placeholder URL
    return f"https://placeholder.example.com/{hash(prompt)}.png"
```

## Pattern: Circuit Breaker

```python
class CircuitBreaker:
    """Stop calling failing services to avoid wasting time."""
    
    def __init__(self, failure_threshold: int = 3, timeout: int = 60):
        self.failures = {}
        self.threshold = failure_threshold
        self.timeout = timeout
    
    def is_open(self, service: str) -> bool:
        """Check if circuit is open (service is down)."""
        if service not in self.failures:
            return False
        fail_time = self.failures[service]
        return (asyncio.get_event_loop().time() - fail_time) < self.timeout
    
    def record_failure(self, service: str):
        """Record a service failure."""
        self.failures[service] = asyncio.get_event_loop().time()
    
    def record_success(self, service: str):
        """Reset failure count on success."""
        self.failures.pop(service, None)
```