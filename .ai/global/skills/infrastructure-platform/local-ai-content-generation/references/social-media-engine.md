# Social Media Content Engine — Session Notes

## Architecture: Mis Redes Sociales

Full-stack content engine built during this session:

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + Vite)                   │
│  - AmplifyPanel (idea input)                                │
│  - ResultPanel (prompt, caption, image preview)             │
│  - PlatformGrid (2x2 platform mockups)                      │
│  - PlatformPreview (modal with mockup + publish button)     │
│  - ManualDiffusion, WhatsAppPanel, HistoryScreen, Settings  │
└──────────────────────────┬──────────────────────────────────┘
                           │ REST API
┌──────────────────────────┴──────────────────────────────────┐
│                 Backend (FastAPI + SQLAlchemy)               │
│  - /api/amplify → LLMPromptAmplifier (Ollama)              │
│  - /api/generate/image → AgnesClient → Pollinations fallback│
│  - /api/campaigns → CRUD with SQLite                        │
│  - /api/diffuse/prepare → Manual diffusion kit              │
│  - Static file serving for /images/                         │
└─────────────────────────────────────────────────────────────┘
```

## Key Technical Decisions

### 1. Language Split Strategy
LLM generates mixed-language output:
- **Spanish**: caption, hashtags, CTA, video script descriptions, system prompt
- **English**: image_prompt (better results from image generators)
- **Why**: Tested both — English image prompts produce more detailed, professional results

### 2. Agnes API Content-Type Fix
Agnes REST API expects `multipart/form-data` (form-urlencoded), NOT JSON:
```python
# WRONG → 422 Unprocessable Entity
response = await client.post("/api/image/generate", json={"prompt": "..."})

# CORRECT
response = await client.post("/api/image/generate", data={"prompt": "..."})
```

This applies to BOTH `/api/image/generate` and `/api/tasks/simple` endpoints.

### 3. Pollinations.ai Fallback
When Agnes API key is invalid/missing:
```python
import httpx
import os

async def generate_with_pollinations(prompt: str, width: int, height: int):
    encoded = prompt.replace(" ", "%20").replace(",", "%2C")
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&nologo=true"
    
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.get(url)
        if response.status_code == 200 and response.headers.get("content-type", "").startswith("image/"):
            filename = hashlib.md5(prompt.encode()).hexdigest()[:12] + ".png"
            save_path = f"data/images/{filename}"
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, "wb") as f:
                f.write(response.content)
            return f"/images/{filename}"
```

### 4. Publication Preview UX
User MUST see content before publishing:
1. Generate image → save to `data/images/` → serve via `StaticFiles`
2. Build mockup per platform with correct aspect ratio
3. Show: image + text overlay + caption + hashtags
4. Provide "Regenerate" and "Publish" buttons
5. Never auto-publish — always require confirmation

### 5. Platform Format Reference
| Platform | Format | Dimensions | Use Case |
|----------|--------|------------|----------|
| Instagram Stories/Reels | 9:16 | 768x1152 | Vertical mobile |
| TikTok | 9:16 | 768x1152 | Vertical mobile |
| Facebook Feed | 16:9 | 1024x768 | Horizontal |
| WhatsApp | 1:1 | 1024x1024 | Square |

## Project Structure

```
mis-redes-sociales/
├── src/
│   ├── server/
│   │   ├── core/
│   │   │   ├── amplifier/          # LLM prompt amplification
│   │   │   │   ├── __init__.py     # async amplify() entry point
│   │   │   │   ├── parser.py       # Extract product/price/offer
│   │   │   │   ├── intent_analyzer.py
│   │   │   │   ├── prompt_builder.py
│   │   │   │   └── platform_adapter.py
│   │   │   ├── llm_amplifier.py   # Ollama integration
│   │   │   ├── agnes_client.py    # Agnes API client
│   │   │   ├── content_generator.py
│   │   │   └── image_service.py   # Pollinations fallback
│   │   ├── api/
│   │   │   ├── campaigns.py       # CRUD endpoints
│   │   │   ├── generate.py        # Image/video generation
│   │   │   ├── diffuse.py         # Manual diffusion kit
│   │   │   ├── whatsapp.py        # Twilio integration
│   │   │   └── publish.py         # Multi-platform publishing
│   │   ├── database/              # SQLAlchemy setup
│   │   ├── models/                # ORM models
│   │   └── main.py                # FastAPI app entry
│   └── client/
│       └── src/
│           ├── App.tsx            # Main layout + Dashboard
│           ├── types.ts           # TypeScript interfaces
│           └── components/
│               ├── AmplifyPanel.tsx
│               ├── ResultPanel.tsx
│               ├── PlatformGrid.tsx
│               ├── PlatformPreview.tsx  # Mockup + publish flow
│               ├── ManualDiffusion.tsx
│               ├── WhatsAppPanel.tsx
│               ├── HistoryScreen.tsx
│               └── SettingsScreen.tsx
├── data/
│   ├── app.db                    # SQLite database
│   └── images/                   # Generated images
├── docs/specs/                   # SPEC documents
├── tests/unit/                   # pytest test suite
├── .env                          # API keys (not tracked)
├── .env.example                  # Template
├── pyproject.toml
└── README.md
```

## Environment Requirements

- Python 3.10+
- Ollama (local or on NAS)
- Agnes Video Generator (local Python, NOT Docker — avoids registry auth)
- Node.js 20+ (for frontend)

## Key Files to Reference

- `src/server/core/llm_amplifier.py` — System prompt, JSON parsing, enum cleaning
- `src/server/core/agnes_client.py` — multipart/form-data pattern
- `src/server/api/generate.py` → `ContentGenerationService._fallback_generate()` — Pollinations integration
- `src/client/src/components/PlatformPreview.tsx` — Mockup modal pattern
- `src/client/src/types.ts` — AmplifyResponse with caption field
