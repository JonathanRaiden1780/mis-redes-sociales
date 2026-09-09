---
name: social-media-content-engine
description: "Build social media content engines with local AI generation."
---

# Social Media Content Engine

Build content engines that transform raw promotional ideas into platform-optimized images, videos, and copy using local AI tools.

## When to Use

- Creating content generation pipelines for Instagram, TikTok, Facebook, WhatsApp
- Building AI-powered marketing tools with local LLMs
- Implementing image/video generation with fallback strategies
- Designing content preview flows before publishing

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Upload   │  │ Amplify  │  │ Preview  │  │ Publish  │   │
│  │  Panel    │  │  Panel   │  │  Modal   │  │  Button  │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
│       │              │              │              │         │
└───────┼──────────────┼──────────────┼──────────────┼─────────┘
        │              │              │              │
┌───────┼──────────────┼──────────────┼──────────────┼─────────┐
│       ▼              ▼              ▼              ▼         │
│  ┌─────────────────────────────────────────────────────┐    │
│  │              FastAPI Backend                         │    │
│  └─────────────────────────────────────────────────────┘    │
│       │              │              │              │         │
│  ┌────┴────┐   ┌─────┴────┐  ┌────┴────┐  ┌─────┴────┐    │
│  │ Upload  │   │ Amplify  │  │Generate │  │ Publish  │    │
│  │   API   │   │   API    │  │   API   │  │   API    │    │
│  └────┬────┘   └─────┬────┘  └────┬────┘  └─────┬────┘    │
│       │              │            │              │          │
│  ┌────┴────┐   ┌─────┴────┐  ┌───┴────┐   ┌────┴────┐    │
│  │  File   │   │  LLM +   │  │ Image/ │   │ Social  │    │
│  │ Storage │   │ Templates│  │ Video  │   │  APIs   │    │
│  └─────────┘   └──────────┘  └────────┘   └─────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## Key Components

### 1. Hybrid Amplification Pipeline
- **Product classification**: Keyword matching (deterministic)
- **Image prompt**: Templates per product category
- **Creative text**: LLM generates only caption, hashtags, CTA
- **Offer detection**: Regex for 2x1, %, discounts

### 2. Image Generation with Fallback
- Primary: Agnes Video Generator (local, requires API key)
- Fallback: Pollinations.ai (free, no key required)
- All images saved locally, served via static files

### 3. Video Generation
- From generated images using ffmpeg
- Text overlay with product offer
- Platform-specific aspect ratios

### 4. Publication Preview
- Mockup per platform showing: image/video + text overlay + caption + hashtags
- User must confirm before publishing
- "Regenerate" button for variations

## User Experience Requirements

### Upload Flow
1. User sees upload area with dashed border
2. On success: green check overlay + border turns green
3. On error: red border + error message
4. Preview of uploaded image with remove button

### Loading States
- Loader must be VISIBLE and CENTERED (not half-spin)
- Show text alongside spinner: "Amplificando..." / "Generando..."
- Disable button during loading

### Preview Modal
- Full-screen overlay with mockup
- Shows actual generated content
- Action buttons: Regenerate, Publish

## Language & Localization

- **User-facing text**: Spanish (Latin American marketing language)
- **Image prompts**: English (better AI generation quality)
- **Hashtags**: Spanish
- **CTAs**: Spanish
- **Error messages**: Spanish

## Platform Specifications

| Platform | Format | Dimensions | Content Type |
|----------|--------|------------|--------------|
| Instagram Stories/Reels | 9:16 | 768x1152 | Image/Video |
| TikTok | 9:16 | 768x1152 | Video preferred |
| Facebook Feed | 16:9 | 1024x768 | Image/Video |
| WhatsApp | 1:1 | 1024x1024 | Image |

## Common Pitfalls

### LLM Hallucination
Small models will invent product details. NEVER trust LLM for:
- Product name/type (use keyword matching)
- Price/offer details (use regex)
- Image subject (use templates)

Trust LLM only for:
- Persuasive caption text
- Relevant hashtags
- Call-to-action phrasing

### Image Generation API Expectations
- Agnes: `multipart/form-data`, not JSON
- Pollinations: Returns image directly (binary), not JSON with URL

### State Management
- Generated image URL must be passed to PlatformPreview components
- Preview modal should show actual generated content, not placeholder

## Video Pipeline Patterns

### Integrated Pipeline (Mis Redes Sociales)
As of September 2026, the video pipeline is fully integrated into the Mis Redes Sociales backend. See `references/video-pipeline-implementation.md` for complete details.

**Architecture:**
```
POST /api/videos/generate → TaskManager.submit() → _run_video_pipeline()
  ├── Step 1: Amplify prompt (optional, via amplifier.py)
  ├── Step 2: AI script enhancement (Gemini/Ollama/HF, optional)
  ├── Step 3: TTS audio (edge-tts, free, no API key)
  ├── Step 4: Background music (HuggingFace MusicGen/local, optional)
  ├── Step 5: Subtitle generation (SRT from script timing)
  ├── Step 6: AI video clip generation (HuggingFace/local, optional)
  └── Step 7: Video assembly (ffmpeg concat + audio + subtitles)
```

**Endpoints:**
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/videos/generate` | POST | Start video generation task |
| `/api/videos/status/{task_id}` | GET | Check task progress (0-100%) |
| `/api/videos/list` | GET | List all tasks |
| `/api/videos/voices` | GET | List available TTS voices |
| `/api/videos/models` | GET | List available AI models |
| `/api/videos/history` | GET | Video generation history |
| `/api/videos/history/stats` | GET | Video generation statistics |
| `/api/videos/{task_id}` | DELETE | Cancel running task |

**File Structure:**
```
src/server/core/
├── voice_service.py          # TTS with Edge TTS (edge-tts library)
├── subtitle_service.py       # SRT generation from script + timing
├── video_assembler.py        # ffmpeg concat, audio merge, subtitle burn
├── task_manager.py           # Async task queue with progress tracking
├── bgm_service.py            # Background music (HF MusicGen + local)
├── script_enhancer.py        # AI script enhancement (Gemini/Ollama/HF)
├── free_video_generator.py   # AI video clip generation (HF/local)
└── video_history.py          # Video history persistence (SQLite)

src/server/api/
└── videos.py                 # REST endpoints + pipeline orchestrator
```

**Key Implementation Details:**

1. **TTS Voices for Spanish:**
   - `es-ES-ElviraNeural-Female` (default)
   - `es-MX-DaliaNeural` (Mexico)
   - Configurable via `voice_name` parameter

2. **AI Script Enhancement (Free Tiers):**
   - **Gemini 2.0 Flash**: 15 req/min, 1500/day — set `GEMINI_API_KEY`
   - **HuggingFace Mistral-7B**: 1000 req/day — set `HF_API_KEY`
   - **Ollama (local)**: Unlimited — set `OLLAMA_BASE_URL` + `OLLAMA_MODEL`

3. **Background Music (Free):**
   - **HuggingFace MusicGen**: 1000 req/day — text-to-music generation
   - **Local generator**: Unlimited — pydub-based ambient tones
   - Mix with voice: `bgm_service.mix_with_audio()` with configurable volume

4. **AI Video Generation (Free):**
   - **HuggingFace Text-to-Video**: 1000 req/day — `ali-vilab/text-to-video-ms-1.7b`
   - **Local fallback**: ffmpeg-based with text overlay

5. **ffmpeg Commands Used:**
   - **Concat**: `ffmpeg -f concat -safe 0 -i list.txt -c:v libx264 -pix_fmt yuv420p`
   - **Audio merge**: Loop video if audio is longer, then `-shortest`
   - **Subtitle burn**: `subtitles='file.srt':force_style='FontSize=28,...'`
   - **Image to video**: `-loop 1 -i img.png -t 3 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"`

6. **Aspect Ratios:**
   - 9:16 → 1080x1920 (TikTok/Reels)
   - 16:9 → 1920x1080 (YouTube)
   - 1:1 → 1080x1080 (Instagram)

7. **Task States:** `pending` → `processing` → `completed` | `failed` | `cancelled`

### MoneyPrinterTurbo-Style Pipeline (Reference)
When building end-to-end video generation from a topic/keyword, use this proven pipeline from [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo):

```
Topic/Keyword → Script (LLM) → TTS Audio → Subtitles → 
Material Search/AI → Video Assembly → Background Music → Final Video
```

## References

- `references/video-pipeline-implementation.md` — **COMPLETE** implementation details (endpoints, ffmpeg commands, pitfalls, September 2026)
- `references/free-ai-services-integration.md` — Free-tier AI service patterns (HF, Gemini, Ollama, Agnes) with fallback chains
- `references/moneyprinterturbo-pipeline.md` — Analysis of MPT pipeline and extraction patterns (reference)
- `references/hybrid-llm-approach.md` — Why hybrid beats pure LLM for small models
- `references/platform-specs.md` — Detailed format specs per platform
- `references/ux-patterns.md` — Loading states, upload feedback, preview flows