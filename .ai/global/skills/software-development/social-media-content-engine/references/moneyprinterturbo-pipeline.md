# MoneyPrinterTurbo Pipeline Analysis

## Source
[https://github.com/harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) — 66k+ stars, MIT license

## What It Does
End-to-end short video generation from a single topic/keyword:
1. Generates script via LLM
2. Synthesizes voiceover via TTS
3. Searches/AI-generates video materials
4. Creates subtitles
5. Assembles final video with optional background music

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     API Layer (FastAPI)                          │
│  POST /api/v1/videos → task_id → GET /tasks/{id} → status      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Task Orchestrator (task.py)                    │
│  1. generate_script() → LLM                                     │
│  2. generate_terms() → LLM search keywords                      │
│  3. generate_audio() → TTS                                      │
│  4. generate_subtitle() → Edge timestamps / Whisper             │
│  5. get_video_materials() → Pexels/Pixabay/AI-gen               │
│  6. generate_video() → moviepy + ffmpeg assembly                │
└─────────────────────────────────────────────────────────────────┘
```

## Key Components Worth Extracting

### 1. `app/services/video.py` — Video Assembly Engine
- **Concatenation**: Uses ffmpeg concat demuxer (not MoviePy) to avoid re-encoding
- **Codec fallback**: libx264 → NVENC/AMF/QSV/VideoToolbox with runtime detection
- **Image sanitization**: Strips corrupted EXIF metadata before processing
- **Resolution tolerance**: Accepts 478x850 (WhatsApp) even when min is 480
- **Material dedup**: Prioritizes unique source clips to avoid repetition

**Critical pattern**: Always add `_VIDEO_DURATION_SAFETY_MARGIN = 0.1s` to avoid frame-rounding black frames at the end.

### 2. `app/services/voice.py` — Multi-Provider TTS
- **Edge TTS**: Free, no API key, Azure-backed
- **Voice format**: `{lang}-{region}-{name}-{Gender}` e.g. `es-ES-ElviraNeural-Female`
- **Other providers**: Azure Speech V2, SiliconFlow, Gemini, ElevenLabs, Fish Audio

### 3. `app/services/subtitle.py` — Auto Subtitles
- **Edge mode**: Uses TTS timestamps (fast, no GPU)
- **Whisper mode**: faster-whisper transcription (accurate, 3GB model)
- **Output**: SRT format

### 4. `app/services/material.py` — Video Materials
- **Stock sources**: Pexels, Pixabay, Coverr (free tiers)
- **AI generation**: WaveSpeed, Volcengine Seedance, OFox, Metaso MiniMax
- **Local**: Upload via API, stored with UUID filenames

### 5. `app/services/llm.py` — Multi-Provider LLM
- **Providers**: OpenAI, Anthropic, Gemini, DeepSeek, Qwen, Ollama, Groq, etc.
- **Reasoning cleanup**: Strips `<think>...</think>` blocks from R1/M3 models
- **Credential sanitization**: Masks API keys in error messages

## Free-Tier Friendly Setup

For zero-cost operation:
- **TTS**: Edge TTS (no API key)
- **Video assembly**: ffmpeg static binary (no install)
- **Subtitles**: TTS timestamp sync
- **LLM**: Ollama local (but Ollama's OpenAI-compat API may not work on all ports)
- **Materials**: Local videos/images only

## Common Pitfalls

### Ollama API Compatibility
Ollama on port 11537 (non-standard) may not respond to `/v1/chat/completions`. Test with:
```bash
curl -s http://localhost:11537/v1/models
```
If empty, the OpenAI-compatible API is not exposed. Use standard port 11434 or use another provider.

### Local Materials Upload
When `video_source: "local"`, you MUST pass `video_materials` with explicit URLs:
```json
{
  "video_source": "local",
  "video_materials": [
    {"provider": "local", "url": "playa.mp4", "duration": 5}
  ]
}
```
Just uploading to `/video_materials` is not enough — the task won't auto-discover them.

### ffmpeg Without sudo
If ffmpeg is not installed system-wide, download a static build:
```bash
curl -L "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz" -o /tmp/ffmpeg.tar.xz
tar -xf /tmp/ffmpeg.tar.xz ffmpeg-master-latest-linux64-gpl/bin/ffmpeg
mkdir -p ~/bin && cp ffmpeg-master-latest-linux64-gpl/bin/ffmpeg ~/bin/
```
Then set `ffmpeg_path = "/home/user/bin/ffmpeg"` in config.toml.

## Integration Decision: Extract, Don't Clone

**Why not clone the whole project?**
- WebUI is Streamlit (not React like Mis Redes)
- Heavy dependency on cloud API keys
- Redis/infrastructure complexity
- ~2300 lines in material.py alone

**What to extract instead:**
- Video assembly patterns (codec fallback, concat demuxer, duration margin)
- TTS multi-provider pattern with Edge TTS default
- Subtitle generation from TTS timestamps
- Task queue with progress tracking (simplified)

## Integration with Mis Redes Sociales

### Proposed Pipeline
```
Tema → Amplificador (nuestro) → Guión → TTS (Edge) → 
Imágenes (Agnes) → Subtítulos → Video final → Publicación
```

### Component Mapping
| MPT Component | Mis Redes Equivalent | Action |
|---------------|---------------------|--------|
| `video_service.py` | `video_service.py` | Extract assembly logic |
| `voice.py` | New service | Add TTS with Edge default |
| `subtitle.py` | New service | Add auto-subtitles |
| `task.py` | Simplify | Use asyncio background tasks |
| `llm.py` | `amplifier.py` | Keep our hybrid approach |

### What NOT to Port
- Stock footage search (we use Agnes)
- Streamlit WebUI (we have React)
- Redis task queue (overkill for single-user)
- Cloud video generation APIs (costly)
