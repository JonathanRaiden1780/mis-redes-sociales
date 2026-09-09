# Pollinations.ai — Free Image Generation Fallback

When Agnes API key is invalid or unavailable, use Pollinations.ai as a free fallback for image generation.

## API

```
GET https://image.pollinations.ai/prompt/{encoded_prompt}?width=W&height=H&nologo=true
```

- Returns JPEG image directly (binary response)
- No API key required
- Rate limited but functional for development

## Python Implementation

```python
import httpx
import hashlib
import os

async def generate_image_pollinations(prompt: str, width: int = 768, height: int = 1152) -> str | None:
    """Generate image using Pollinations.ai. Returns local file path or None."""
    encoded_prompt = prompt.replace(" ", "%20").replace(",", "%2C")
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
    
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.get(url)
        
        if response.status_code == 200 and response.headers.get("content-type", "").startswith("image/"):
            filename = f"{hashlib.md5(prompt.encode()).hexdigest()[:12]}.png"
            save_dir = "data/images"
            os.makedirs(save_dir, exist_ok=True)
            save_path = f"{save_dir}/{filename}"
            
            with open(save_path, "wb") as f:
                f.write(response.content)
            
            return f"/images/{filename}"
    
    return None
```

## Platform Dimensions

| Platform | Width | Height | Ratio |
|----------|-------|--------|-------|
| Instagram Stories | 768 | 1152 | 9:16 |
| TikTok | 768 | 1152 | 9:16 |
| Facebook Feed | 1024 | 768 | 4:3 |
| Twitter/X | 1024 | 512 | 2:1 |

## Integration Pattern

```python
async def generate_with_fallback(prompt: str, platform: str) -> GenerationResult:
    # 1. Try Agnes (if API key configured)
    agnes_result = await try_agnes(prompt)
    if agnes_result.success:
        return agnes_result
    
    # 2. Fallback to Pollinations
    image_url = await generate_image_pollinations(prompt)
    if image_url:
        return GenerationResult(success=True, result_url=image_url, provider="pollinations")
    
    # 3. Final fallback: placeholder
    return GenerationResult(success=False, error="All providers failed")
```
