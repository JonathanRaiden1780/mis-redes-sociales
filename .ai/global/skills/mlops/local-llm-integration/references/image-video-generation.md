# Free Image Generation APIs

## Pollinations.ai (Recommended Free Option)

A free image generation API that requires no API key and works well for social media content.

### Usage

```python
import httpx

async def generate_image(prompt: str, width: int = 768, height: int = 1152) -> str:
    """Generate image using Pollinations.ai. Returns local file path."""
    encoded_prompt = prompt.replace(" ", "%20").replace(",", "%2C")
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
    
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.get(url)
        if response.status_code == 200 and response.headers.get("content-type", "").startswith("image/"):
            # Save locally
            filename = hashlib.md5(prompt.encode()).hexdigest()[:12] + ".png"
            save_path = f"data/images/{filename}"
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, "wb") as f:
                f.write(response.content)
            return f"/images/{filename}"
    return None
```

### Key Details

- **No API key required**
- **Free tier**: Generous rate limits
- **Response time**: 5-30 seconds typical
- **Image format**: JPEG
- **Recommended sizes**:
  - Instagram Stories/TikTok: 768x1152 (9:16)
  - Facebook/WhatsApp: 1024x768 (4:3) or 1024x1024 (1:1)
- **Parameters**:
  - `width` / `height`: Output dimensions
  - `nologo=true`: Removes Pollinations watermark

### Template-Based Prompts

For consistent quality, use product-specific templates:

```python
IMAGE_TEMPLATES = {
    "labial": "Professional beauty product photography, vibrant lipstick tube with gold cap, twisted up showing the bullet, on white marble surface with soft pink rose petals, diffused studio lighting, warm pink and gold palette, shallow depth of field, 85mm macro lens, cosmetic advertising, vertical 9:16",
    "perfume": "Professional luxury product photography, premium perfume bottle with elegant design, floating on dark marble surface with golden particles and soft bokeh, dramatic side lighting, warm amber and gold color palette, shallow depth of field, 85mm lens, high-end cosmetic advertising, vertical 9:16",
    "default": "Professional product photography, the product elegantly displayed on clean background, studio lighting, commercial advertising style, high-end aesthetic, vertical 9:16"
}
```

### Fallback Chain

When building image generation services, use a fallback chain:

1. Try primary provider (e.g., Agnes with API key)
2. Fall back to Pollinations.ai (free, no key needed)
3. Last resort: placeholder image

### ffmpeg Video Generation

For video generation from images (Instagram Reels/Stories):

**IMPORTANT**: Some ffmpeg builds (especially static binaries from imageio-ffmpeg) lack the `drawtext` filter. Use **Pillow + imageio** as fallback.

#### ffmpeg (if drawtext filter is available)

```python
import asyncio

async def create_video(image_path: str, output_path: str, text_overlay: str, duration: int = 6):
    """Create video from image using ffmpeg."""
    vf_chain = f"scale=768:1152:force_original_aspect_ratio=decrease,pad=768:1152:(ow-iw)/2:(oh-ih)/2"
    if text_overlay:
        safe_text = text_overlay.replace(":", "\\:").replace("'", "")
        vf_chain += f",drawtext=text='{safe_text}':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.5"
    
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", image_path,
        "-vf", vf_chain, "-t", str(duration),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", output_path,
    ]
    
    process = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    await process.communicate()
    return process.returncode == 0
```

#### Pillow + imageio (recommended for compatibility)

Use this when ffmpeg doesn't have the `drawtext` filter or when you need more control:

```python
from PIL import Image, ImageDraw, ImageFont
import imageio

async def create_animated_video(
    image_path: str, text_overlay: str, output_path: str,
    width: int = 768, height: int = 1152, duration: int = 6,
    animation: str = "zoom_in"
):
    """Create animated video with Pillow + imageio."""
    img = Image.open(image_path).convert("RGB")
    img = img.resize((width, height), Image.Resampling.LANCZOS)
    
    fps = 24
    num_frames = duration * fps
    frames = []
    
    for i in range(num_frames):
        progress = i / num_frames
        
        # Apply animation (zoom_in, zoom_out, pan, fade)
        if animation == "zoom_in":
            zoom = 1.0 + (progress * 0.3)
            new_size = (int(width * zoom), int(height * zoom))
            resized = img.resize(new_size, Image.Resampling.LANCZOS)
            left = (new_size[0] - width) // 2
            top = (new_size[1] - height) // 2
            frame = resized.crop((left, top, left + width, top + height))
        else:
            frame = img.copy()
        
        # Add text overlay with animation (slide-up)
        if text_overlay:
            draw = ImageDraw.Draw(frame)
            font = ImageFont.load_default()
            bbox = draw.textbbox((0, 0), text_overlay, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # Slide up from bottom
            start_y = height + text_height
            end_y = height - text_height - 40
            current_y = int(start_y + (end_y - start_y) * min(progress * 3, 1.0))
            x = (width - text_width) // 2
            
            # Background box
            padding = 20
            draw.rectangle(
                [x - padding, current_y - padding, x + text_width + padding, current_y + text_height + padding],
                fill=(0, 0, 0)
            )
            draw.text((x, current_y), text_overlay, fill=(255, 255, 255), font=font)
        
        frames.append(np.array(frame))
    
    writer = imageio.get_writer(output_path, fps=fps, quality=8)
    for frame in frames:
        writer.append_data(frame)
    writer.close()
    
    return True
```

### Reference Image Enhancement

When a user uploads a product image, enhance it instead of generating from scratch:

```python
from PIL import Image, ImageEnhance, ImageFilter

def enhance_reference_image(ref_path: str, width: int, height: int) -> str:
    """Enhance a reference image with professional filters."""
    img = Image.open(ref_path).convert("RGB")
    img = img.resize((width, height), Image.Resampling.LANCZOS)
    
    # Apply enhancements
    img = img.filter(ImageFilter.SHARPEN)
    img = ImageEnhance.Contrast(img).enhance(1.2)
    img = ImageEnhance.Brightness(img).enhance(1.1)
    img = ImageEnhance.Color(img).enhance(1.15)
    
    # Save
    filename = f"enhanced_{hashlib.md5(ref_path.encode()).hexdigest()[:12]}.png"
    img.save(f"data/images/{filename}")
    return f"/images/{filename}"
```