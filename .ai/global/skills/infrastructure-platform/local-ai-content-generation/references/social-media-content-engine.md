# Social Media Content Engine Patterns

## Overview
Build a content engine that transforms product ideas into social media posts with preview-before-publish workflow.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Content Engine                         │
│  (FastAPI Backend + React Frontend)                     │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
   ┌────┴────┐  ┌────┴────┐  ┌────┴────┐
   │ Ollama  │  │  Agnes  │  │Pollinations│
   │ (LLM)   │  │ (Media) │  │  (Free)   │
   │:11537   │  │ :8765   │  │   API     │
   └─────────┘  └─────────┘  └─────────┘
   Prompt        Video/Image   Free fallback
   amplification generation    if Agnes fails
```

## Publication Preview Flow (CRITICAL)
Users need to see content BEFORE publishing:

1. Generate image → save locally, serve via static files
2. Build mockup per platform (Instagram 9:16, TikTok 9:16, Facebook 16:9, WhatsApp 1:1)
3. Show: image + text overlay + caption + hashtags
4. Provide "Regenerate" and "Publish" buttons
5. **Never auto-publish** — always require user confirmation

### Platform Format Reference
| Platform | Format | Aspect Ratio | Dimensions |
|----------|--------|--------------|------------|
| Instagram Stories/Reels | 9:16 | 768x1152 |
| TikTok | 9:16 | 768x1152 |
| Facebook Feed | 16:9 | 1024x768 |
| WhatsApp | 1:1 | 1024x1024 |

## Image Generation Pipeline

### 1. Hybrid Approach (Product + LLM)
```python
async def amplify(raw_idea: str) -> AmplifiedResult:
    # Deterministic (no hallucination)
    product_type = classify_product(raw_idea)
    image_prompt = build_image_prompt(raw_idea, product_type)
    sale_type = detect_sale_type(raw_idea)
    text_overlay = build_text_overlay(raw_idea)
    
    # LLM (creative only)
    llm_result = await get_creative_text(raw_idea)
    
    return AmplifiedResult(
        image_prompt=image_prompt,  # template-based
        caption=llm_result.caption,  # LLM
        hashtags=llm_result.hashtags,  # LLM
        cta=llm_result.cta,  # LLM
        sale_type=sale_type,  # regex
        text_overlay=text_overlay,  # regex
    )
```

### 2. Free Image Fallback (Pollinations.ai)
When Agnes API key is invalid/missing:
```python
import httpx
import hashlib
import os

async def generate_image_free(prompt: str, width: int, height: int) -> str:
    encoded_prompt = prompt.replace(" ", "%20").replace(",", "%2C")
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
    
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.get(url)
        if response.status_code == 200:
            filename = f"{hashlib.md5(prompt.encode()).hexdigest()[:12]}.png"
            save_path = f"data/images/{filename}"
            with open(save_path, "wb") as f:
                f.write(response.content)
            return f"/images/{filename}"
```

### 3. Product Classification (Keyword Matching)
```python
PRODUCT_KEYWORDS = {
    "perfume": ["perfume", "fragancia", "aroma", "colonía", "esencia"],
    "labial": ["labial", "labiales", "lipstick", "pintalabios", "brillo"],
    "zapato": ["zapato", "zapatos", "tenis", "sneakers", "calzado", "botas"],
    "ropa": ["ropa", "camiseta", "pantalón", "vestido", "chaqueta", "jean"],
    "tecnologia": ["celular", "teléfono", "laptop", "computadora", "tablet", "tecnología"],
    "comida": ["comida", "restaurante", "alimento", "bebida", "postre", "desayuno"],
}

def classify_product(raw_idea: str) -> str:
    idea_lower = raw_idea.lower()
    for product_type, keywords in PRODUCT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in idea_lower:
                return product_type
    return "default"
```

## Video Generation

### From Image to Video (Pillow + imageio)
When ffmpeg drawtext filter unavailable, use Pillow:
```python
from PIL import Image, ImageDraw, ImageFont
import imageio
import numpy as np

def create_video_from_image(image_path: str, text_overlay: str, output_path: str):
    img = Image.open(image_path).convert("RGB")
    img = img.resize((768, 1152), Image.Resampling.LANCZOS)
    
    # Add text overlay
    if text_overlay:
        draw = ImageDraw.Draw(img)
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
        bbox = draw.textbbox((0, 0), text_overlay, font=font)
        x = (768 - (bbox[2] - bbox[0])) // 2
        y = (1152 - (bbox[3] - bbox[1])) // 2
        draw.rectangle([x-20, y-20, x+bbox[2]-bbox[0]+20, y+bbox[3]-bbox[1]+20], fill=(0,0,0))
        draw.text((x, y), text_overlay, fill=(255,255,255), font=font)
    
    # Create video frames
    fps = 24
    duration = 6
    frames = [np.array(img)] * (duration * fps)
    
    writer = imageio.get_writer(output_path, fps=fps, quality=8)
    for frame in frames:
        writer.append_data(frame)
    writer.close()
```

### Animated Videos (CRITICAL FOR ENGAGEMENT)
Static image videos are boring. Use these animation patterns:

```python
def _apply_zoom_in(self, img, progress, width, height):
    """Zoom from 1.0 to 1.3"""
    zoom = 1.0 + (progress * 0.3)
    new_width, new_height = int(width * zoom), int(height * zoom)
    resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    left = (new_width - width) // 2
    top = (new_height - height) // 2
    return resized.crop((left, top, left + width, top + height))

def _apply_zoom_out(self, img, progress, width, height):
    """Zoom from 1.3 to 1.0"""
    zoom = 1.3 - (progress * 0.3)
    new_width, new_height = int(width * zoom), int(height * zoom)
    resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    background = img.copy()
    left = (width - new_width) // 2
    top = (height - new_height) // 2
    background.paste(resized, (left, top))
    return background

def _apply_pan(self, img, progress, width, height):
    """Pan left to right with slight zoom (Ken Burns)"""
    zoom = 1.1
    new_width, new_height = int(width * zoom), int(height * zoom)
    resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    max_offset = new_width - width
    left = int(max_offset * progress)
    top = (new_height - height) // 2
    return resized.crop((left, top, left + width, top + height))

def _apply_fade(self, img, progress, width, height):
    """Fade in/out"""
    if progress < 0.2:
        alpha = progress / 0.2
    elif progress > 0.8:
        alpha = (1.0 - progress) / 0.2
    else:
        alpha = 1.0
    faded = img.copy()
    if alpha < 1.0:
        faded = Image.blend(Image.new('RGB', (width, height), (0, 0, 0)), faded, alpha)
    return faded

def _add_animated_text(self, frame, text_overlay, progress, width, height):
    """Slide-up text animation"""
    draw = ImageDraw.Draw(frame)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
    except Exception:
        font = ImageFont.load_default()
    
    bbox = draw.textbbox((0, 0), text_overlay, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Slide up from bottom
    start_y = height + text_height
    end_y = height - text_height - 40
    current_y = int(start_y + (end_y - start_y) * min(progress * 3, 1.0))
    x = (width - text_width) // 2
    
    padding = 20
    draw.rectangle(
        [x - padding, current_y - padding, x + text_width + padding, current_y + text_height + padding],
        fill=(0, 0, 0, 180)
    )
    draw.text((x, current_y), text_overlay, fill=(255, 215, 0), font=font)
    return frame
```

### Video Generation Flow (CORRECT ORDER)
```python
async def generate_video(request):
    # 1. Generate image from prompt (or use reference image)
    image_result = await image_service.generate(prompt=prompt, ...)
    
    # 2. Create video from generated image with animations
    video_result = await video_service.generate(
        image_path=image_result.local_path,
        text_overlay=prompt[:30],
        duration=6,
        animation="zoom_in",
        reference_image=request.reference_image,  # Use uploaded image if available
    )
```

### Using Reference Image in Video (CRITICAL)
When user uploads a product image, use it as the BASE for video:
```python
async def generate(self, image_path, reference_image=None, ...):
    if reference_image and os.path.exists(reference_image):
        # Use uploaded product image as base
        img = Image.open(reference_image)
        img = img.convert("RGB")
        img = img.resize((width, height), Image.Resampling.LANCZOS)
        
        # Create frames with animations directly from reference
        frames = []
        for i in range(num_frames):
            progress = i / num_frames
            frame = self._apply_zoom_in(img, progress, width, height)
            if text_overlay:
                frame = self._add_animated_text(frame, text_overlay, progress, width, height)
            frames.append(np.array(frame))
        
        # Save video
        writer = imageio.get_writer(output_path, fps=24, quality=8)
        for frame in frames:
            writer.append_data(frame)
        writer.close()
```

## Image Upload & Enhancement

### Upload Endpoint
```python
@router.post("/image")
async def upload_image(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(400, "Formato no permitido")
    
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:  # 10MB
        raise HTTPException(400, "Archivo muy grande")
    
    filename = f"{timestamp}_{hash[:12]}{ext}"
    with open(f"data/uploads/{filename}", "wb") as f:
        f.write(content)
    
    return {"success": True, "url": f"/uploads/{filename}"}
```

### Enhancement (Pillow)
```python
from PIL import Image, ImageEnhance, ImageFilter

def enhance_image(image_path: str) -> str:
    img = Image.open(image_path).convert("RGB")
    
    # Apply enhancements
    img = img.filter(ImageFilter.SHARPEN)
    img = ImageEnhance.Contrast(img).enhance(1.2)
    img = ImageEnhance.Brightness(img).enhance(1.1)
    img = ImageEnhance.Color(img).enhance(1.1)
    
    output_path = image_path.replace(".png", "_enhanced.png")
    img.save(output_path, "PNG", quality=95)
    return output_path
```

## Common Pitfalls

### Agnes API Content-Type (CRITICAL)
Agnes expects `multipart/form-data`, NOT `application/json`:
```python
# WRONG - returns 422
response = await client.post("/api/image/generate", json={"prompt": "..."})

# CORRECT
response = await client.post("/api/image/generate", data={"prompt": "..."})
```

### LLM Enum Parsing
LLMs return enum descriptions instead of values:
```python
# Model returns: "auto-detect based on product type: high-quality..."
# Expected: "auto-detect"
if "|" in val and len(val) < 50:
    return "auto-detect"
val = val.split(":")[-1].strip()
if val.startswith("auto-detect"):
    return "auto-detect"
```

### Async in FastAPI
Always use `await` directly in async endpoints. Never use `asyncio.run()` or `ThreadPoolExecutor` inside async contexts.

### ffmpeg drawtext Not Available
Some ffmpeg builds lack drawtext filter. Use Pillow + imageio as fallback for video generation.

## User Feedback That Shaped This
- User corrected hallucination: "labiales nuevos" generated "labiales para auto"
- User wants preview before publishing: "en el recuadro de instagram que me muestre la imagen y el contenido"
- User wants creative videos: "el video debe ser creativo y tener el contexto de lo que se busca publicitar"
- User wants upload working: "se puede cargar una imagen del producto para que la mejore con la IA"