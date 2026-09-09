# MoneyPrinterTurbo Pipeline Analysis

Study of MoneyPrinterTurbo's architecture and what components are worth adapting to other projects.

## Repository
- GitHub: https://github.com/harry0703/MoneyPrinterTurbo
- License: MIT
- Stars: 66,000+
- Language: Python (FastAPI)

## What MoneyPrinterTurbo Does

**End-to-end video generation from a single topic:**
1. Generate script from topic/keyword (LLM)
2. Extract search keywords for footage (LLM)
3. Search and download stock footage (Pexels/Pixabay/Coverr)
4. Generate TTS audio narration (Edge TTS/Azure/ElevenLabs)
5. Generate subtitles (Edge timestamps or Whisper)
6. Assemble video with transitions (moviepy + ffmpeg)
7. Add background music (local or AI-generated)
8. Export HD video

## Architecture Strengths

### Modular Service Layer
```
app/
├── services/
│   ├── video.py          # Video assembly (moviepy + ffmpeg)
│   ├── voice.py          # TTS providers (Edge, Azure, ElevenLabs)
│   ├── subtitle.py       # Subtitle generation (edge/whisper)
│   ├── material.py       # Stock footage search (Pexels/Pixabay)
│   ├── task.py           # Async task orchestration
│   ├── llm.py            # LLM provider abstraction
│   └── bgm.py            # Background music
├── controllers/
│   └── v1/
│       └── video.py      # REST API endpoints
└── models/
    └── schema.py         # Pydantic models
```

### Task Queue Pattern
- Supports both InMemory and Redis task managers
- Semaphore-controlled concurrent tasks
- Progress tracking (0-100%)
- Stage reporting
- Cancellation support

### LLM Provider Abstraction
- OpenAI, Claude, Gemini, DeepSeek, Kimi, Qwen, Ollama, etc.
- OpenAI-compatible API support
- Per-request config snapshots

## What to Adapt vs What to Skip

### ✅ ADAPT (High Value)
1. **Video Assembly Pipeline** (`video.py`)
   - ffmpeg concat demuxer for clip joining
   - Hardware encoder detection with fallback
   - Text overlay with drawtext filter
   - Subtitle burning

2. **TTS Service** (`voice.py`)
   - Edge TTS integration (free, no API key)
   - Multi-provider support pattern
   - Rate/volume adjustment

3. **Subtitle Service** (`subtitle.py`)
   - Edge timestamp-based subtitles
   - Whisper transcription fallback
   - SRT generation and correction

4. **Task System** (`task.py`)
   - Async pipeline orchestration
   - Stage-based progress reporting
   - Error handling per stage

### ⚠️ ADAPT WITH CAUTION
5. **Material Service** (`material.py`)
   - Requires API keys (Pexels/Pixabay)
   - Good pattern but needs fallback to local/AI generation

6. **WebUI** (Streamlit)
   - Heavy dependency
   - Consider React/Vite instead for modern frontends

### ❌ SKIP (Low Value for Integration)
7. **BGM Service** - Can be added later
8. **LoomLoom Integration** - Proprietary service
9. **Cross-posting** - Build natively instead

## Key Technical Decisions

### ffmpeg over moviepy for Assembly
- **Why**: ffmpeg is faster, more reliable, better quality
- **When to use moviepy**: Complex animations, Ken Burns effects, compositing
- **Pattern**: Use moviepy for frame generation, ffmpeg for final assembly

### Edge TTS as Default
- **Why**: Free, no API key, fast, good quality
- **Limitations**: Requires internet, Microsoft rate limits
- **Fallback**: Local TTS (Piper, Coqui) for offline use

### Async Task Queue
- **Why**: Video generation takes minutes, not seconds
- **Pattern**: Return task_id immediately, poll for progress
- **Alternative**: WebSockets for real-time updates

## Integration Checklist

- [ ] ffmpeg installed and in PATH (static build recommended)
- [ ] TTS provider configured (Edge TTS for free option)
- [ ] Stock footage source (Pexels API or local images)
- [ ] LLM provider (optional, can use custom scripts)
- [ ] Task queue (InMemory for single-server, Redis for multi-server)
- [ ] Storage directory structure (`data/videos`, `data/audio`, etc.)

## Lessons Learned from Integration

1. **ffmpeg static build is essential** — system package managers often have outdated versions
2. **Edge TTS is production-ready** — no API key needed, good Spanish support
3. **Ollama's OpenAI-compatible API is unreliable** — use native endpoints
4. **Async task progress matters** — users need feedback during long operations
5. **Subtitle timing is tricky** — use speech rate estimation when TTS timestamps unavailable
