# Video Pipeline Implementation (September 2026)

## Overview
The Mis Redes Sociales video pipeline generates short-form videos from a topic or script, combining TTS audio, subtitles, optional background music, optional AI video clips, and image clips into a final MP4 video.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    API Layer (FastAPI)                        │
│  POST /api/videos/generate → task_id                        │
│  GET /api/videos/status/{task_id} → progress                │
│  GET /api/videos/voices → available TTS voices              │
│  GET /api/videos/models → available AI models               │
│  GET /api/videos/history → video history                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                  Task Manager (asyncio)                       │
│  - Semaphore-based concurrency (max 2)                       │
│  - Progress tracking (0-100%)                                │
│  - State: pending → processing → completed/failed/cancelled  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Video Pipeline (_run_video_pipeline)            │
│  1. Amplify prompt (optional)                                │
│  2. AI script enhancement (optional, Gemini/Ollama/HF)       │
│  3. TTS audio (edge-tts)                                     │
│  4. Background music (optional, HF MusicGen/local)           │
│  5. Subtitle generation (SRT)                                │
│  6. AI video clip generation (optional, HF/local)            │
│  7. Video assembly (ffmpeg)                                  │
└─────────────────────────────────────────────────────────────┘
```

## Components

### 1. voice_service.py — Text-to-Speech
- **Provider**: Edge TTS (Azure Speech) — free, no API key
- **Library**: `edge-tts` (Python)
- **Default voice**: `es-ES-ElviraNeural-Female`
- **Rate/Volume**: Configurable (e.g., `+0%`, `-5%`)
- **Output**: MP3 file
- **Duration detection**: ffprobe (fallback if mutagen not available)

**Usage:**
```python
service = get_voice_service()
result = await service.generate_tts(
    text="Hola mundo",
    language="es",
    voice_name="es-ES-ElviraNeural-Female",
)
# result.audio_path → /path/to/audio.mp3
# result.duration → 3.5 (seconds)
```

### 2. subtitle_service.py — Subtitle Generation
- **Input**: Script text + audio duration
- **Method**: Evenly distribute script segments across audio duration
- **Output**: SRT file
- **Max chars per line**: 40 (configurable)
- **Max lines per segment**: 2
- **Burn-in**: ffmpeg `subtitles` filter

**Usage:**
```python
service = get_subtitle_service()
result = service.generate_from_script(
    script="Este es un video...",
    audio_duration=7.0,
)
# result.srt_path → /path/to/subtitles.srt
```

### 3. video_assembler.py — Video Assembly
- **Tool**: ffmpeg (must be in PATH or configured)
- **Process**:
  1. Prepare clips (resize to 1080x1920 or 1920x1080)
  2. Concatenate clips using ffmpeg concat demuxer
  3. Add audio (loop video if audio is longer)
  4. Add text overlay (optional)
  5. Burn subtitles (optional)

**ffmpeg Commands:**
```bash
# Image to video clip
ffmpeg -y -loop 1 -i image.png -c:v libx264 -t 3 -pix_fmt yuv420p \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" \
  -r 30 clip.mp4

# Concatenate clips
ffmpeg -y -f concat -safe 0 -i list.txt -c:v libx264 -pix_fmt yuv420p -r 30 output.mp4

# Add audio
ffmpeg -y -i video.mp4 -i audio.mp3 -c:v copy -c:a aac -b:a 192k -shortest output.mp4

# Burn subtitles
ffmpeg -y -i video.mp4 -vf "subtitles='subs.srt':force_style='FontSize=28,PrimaryColour=&H00ffffff'" -c:a copy output.mp4
```

### 4. bgm_service.py — Background Music
- **Primary**: HuggingFace MusicGen (free tier, 1000 req/day)
- **Fallback**: Local generator (pydub, unlimited)
- **Mix**: Combines BGM with voice audio at configurable volume

**Usage:**
```python
service = get_bgm_service()
result = await service.generate_from_prompt(
    prompt="upbeat summer pop",
    duration=30,
)
# result.audio_path → /path/to/bgm.wav

# Mix with voice
mixed = service.mix_with_audio(
    bgm_path=result.audio_path,
    voice_path="voice.mp3",
    bgm_volume=0.2,
)
```

### 5. script_enhancer.py — AI Script Enhancement
- **Gemini 2.0 Flash** (free): 15 req/min, 1500/day — requires `GEMINI_API_KEY`
- **HuggingFace Mistral-7B** (free): 1000 req/day — requires `HF_API_KEY`
- **Ollama** (local): Unlimited — requires `OLLAMA_BASE_URL` + `OLLAMA_MODEL`

**Usage:**
```python
enhancer = get_script_enhancer()
result = await enhancer.enhance(
    script="Video sobre vacaciones.",
    tone="engaging",
    style="social_media",
)
# result.enhanced_script → improved script
# result.model_used → "gemini-2.0-flash", "mistral-7b", or "ollama-qwen2.5:3b"
```

### 6. free_video_generator.py — AI Video Generation
- **HuggingFace Text-to-Video**: `ali-vilab/text-to-video-ms-1.7b` (free tier)
- **Local fallback**: ffmpeg with text overlay

**Usage:**
```python
generator = get_free_video_generator()
result = await generator.generate_from_prompt(
    prompt="beach sunset",
    duration=5,
    aspect_ratio="9:16",
)
# result.video_path → /path/to/video.mp4
# result.model_used → "ali-vilab/text-to-video-ms-1.7b" or "local_ffmpeg"
```

### 7. image_generation_service.py — AI Image Generation
- **HuggingFace (SDXL/FLUX)**: Free tier, 1000 req/day — requires `HF_API_KEY`
- **Local Stable Diffusion**: If available (ports 7860, 7861, 8188)
- **Fallback**: Placeholder with topic text

**Usage:**
```python
service = get_image_generation_service()
result = await service.generate(
    prompt="a beautiful beach sunset, professional photography",
    width=1080,
    height=1920,
)
# result.image_path → /path/to/image.png
# result.model_used → "stabilityai/stable-diffusion-xl-base-1.0" or "placeholder"
```

### 8. video_history.py — Video History Persistence
- **Database**: SQLite via SQLAlchemy
- **Track**: Task ID, topic, script, AI enhancements, video URL, status
- **Stats**: Total, completed, failed, duration, success rate

**Usage:**
```python
service = get_video_history_service()
service.create_record(task_id, {"topic": "...", "script": "..."})
service.update_record(task_id, {"state": "completed", "video_url": "..."})
records = service.get_all_records(limit=50)
stats = service.get_stats()
# stats → {"total": 10, "completed": 8, "failed": 2, "total_duration": 120.5, "success_rate": 80.0}
```

### 8. task_manager.py — Task Queue
- **Concurrency**: asyncio.Semaphore (default max 2)
- **States**: `pending`, `processing`, `completed`, `failed`, `cancelled`
- **Progress**: 0-100 integer
- **Stages**: `starting`, `amplifying`, `enhancing_script`, `generating_audio`, `generating_bgm`, `generating_subtitles`, `generating_images`, `assembling_video`, `completed`

**Usage:**
```python
task_manager = get_task_manager()
task_id = await task_manager.submit(func=_run_video_pipeline, params={...})
task = task_manager.get_task(task_id)
# task.state, task.progress, task.stage, task.error, task.result
```

### 9. videos.py — API Router
**Prefix**: `/api/videos`

| Endpoint | Method | Body/Params | Response |
|----------|--------|-------------|----------|
| `/generate` | POST | `{topic, script, enhance_script, bgm_enabled, bgm_prompt, ...}` | `{task_id, message}` |
| `/status/{task_id}` | GET | — | `{task_id, state, progress, stage, error, result}` |
| `/list` | GET | — | `{tasks: [...], total}` |
| `/voices` | GET | — | `{voices: [{code, voice}]}` |
| `/models` | GET | — | `{script_enhancers: {...}, video_generators: {...}, bgm_sources: {...}}` |
| `/history` | GET | `?limit=50&offset=0&state=completed` | `{videos: [...], total}` |
| `/history/stats` | GET | — | `{total, completed, failed, total_duration, success_rate}` |
| `/{task_id}` | DELETE | — | `{message}` |

**Request Schema:**
```python
class VideoGenerationRequest(BaseModel):
    topic: str
    script: str = ""
    enhance_script: bool = True
    script_tone: str = "engaging"
    script_style: str = "social_media"
    voice_name: str = ""
    language: str = "es"
    voice_rate: str = "+0%"
    aspect_ratio: str = "9:16"
    clip_duration: float = 3.0
    bgm_enabled: bool = False
    bgm_prompt: str = "upbeat summer pop"
    bgm_volume: float = 0.2
    use_ai_video: bool = False
    text_overlay: str = ""
    generate_subtitles: bool = True
    use_amplifier: bool = True
    images: list[str] = []
```

## Integration with Amplifier

The pipeline optionally uses the existing `amplifier.py` to enhance the topic before generating the script:

```python
if use_amplifier:
    amp_result = await amplify(topic)
    if not script and amp_result.amplified_prompt.caption:
        script = amp_result.amplified_prompt.caption
```

## Storage Layout

```
data/
├── audio/           # TTS-generated MP3 files
├── subtitles/       # SRT subtitle files
├── videos/          # Final MP4 videos
│   └── .temp/       # Temporary files (cleaned after assembly)
├── ai_videos/       # AI-generated video clips
├── bgm/             # Background music files
└── images/          # Source images for video clips
```

## Common Patterns

### Pattern: Generate Video with BGM and AI Enhancement
```bash
curl -X POST http://localhost:8000/api/videos/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Vacaciones en la playa",
    "script": "Disfruta de las vacaciones...",
    "enhance_script": true,
    "script_tone": "engaging",
    "bgm_enabled": true,
    "bgm_prompt": "relaxing summer beach vibes",
    "bgm_volume": 0.2,
    "aspect_ratio": "9:16"
  }'
```

### Pattern: Check Progress
```bash
curl http://localhost:8000/api/videos/status/{task_id}
```

### Pattern: Get Available Models
```bash
curl http://localhost:8000/api/videos/models
```

### Pattern: View History
```bash
curl http://localhost:8000/api/videos/history?limit=10
curl http://localhost:8000/api/videos/history/stats
```

### Pattern: Task Progress Updates
The `_update_progress(task, progress, stage)` helper updates task progress from within the pipeline:
```python
_update_progress(_task, 20, "generating_audio")
```

## Pitfalls & Solutions

### 1. ffmpeg Not Found
**Symptom**: `FileNotFoundError: ffmpeg`
**Solution**: Download static build:
```bash
curl -L "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz" -o /tmp/ffmpeg.tar.xz
tar -xf /tmp/ffmpeg.tar.xz ffmpeg-master-latest-linux64-gpl/bin/ffmpeg
mkdir -p ~/bin && cp ffmpeg-master-latest-linux64-gpl/bin/ffmpeg ~/bin/
```

### 2. TTS Duration Returns 0.0
**Symptom**: `audio_duration: 0.0` in result
**Cause**: mutagen not installed, ffprobe fallback failed
**Fix**: Install mutagen (`pip install mutagen`) or ensure ffprobe is available

### 3. Video Has No Audio
**Symptom**: Video plays silently
**Cause**: Audio file path doesn't exist, or ffmpeg `-shortest` flag not applied
**Fix**: Check `tts_result.success` before assembly; verify ffmpeg command includes `-shortest`

### 4. Subtitles Not Visible
**Symptom**: Video plays without subtitles
**Cause**: Subtitle burn filter failed, or SRT file is empty
**Fix**: Check `sub_result.success`; verify SRT file content with `cat subtitle.srt`

### 5. No Images Provided
**Symptom**: "No video clips or images provided"
**Cause**: `images` array is empty AND `use_ai_video` is false
**Fix**: Either provide image paths, enable `use_ai_video`, or let the system create a placeholder

### 6. Database Session Generator Error
**Symptom**: `'generator' object has no attribute 'rollback'`
**Cause**: Using `get_db()` (generator) instead of `SessionLocal()` (session)
**Fix**: Direct services should use `SessionLocal()` from `src.server.database`, not the generator `get_db()`

### 7. ffprobe Not Found
**Symptom**: `FileNotFoundError: ffprobe` or `Audio mixing failed: ffprobe`
**Cause**: ffprobe not in PATH or ~/bin
**Fix**: Download from ffmpeg static build and place in ~/bin:
```bash
cd /tmp && tar -xf ffmpeg.tar.xz ffmpeg-master-latest-linux64-gpl/bin/ffprobe
cp ffmpeg-master-latest-linux64-gpl/bin/ffprobe ~/bin/ffprobe && chmod +x ~/bin/ffprobe
```

### 8. .env File Not Loading
**Symptom**: API keys from .env not available in services
**Cause**: `load_dotenv()` uses CWD which may not be project root
**Fix**: Always use absolute path:
```python
from pathlib import Path
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)
```

### 9. Agnes API Key Not Configured
**Symptom**: `400 - {"detail":"请先配置 API Key..."}`
**Cause**: Agnes server doesn't have API key in its .env
**Fix**: Add to agnes-source/.env: `AGNES_API_KEY=sk-...` and restart Agnes

### 10. HuggingFace DNS Resolution Failure
**Symptom**: `[Errno -5] No address associated with hostname`
**Cause**: No internet connection or DNS not resolving
**Fix**: System will use local fallback (placeholder + TTS). Check internet with `curl -I https://huggingface.co`

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `output_dir` (videos) | `data/videos` | Where final videos are saved |
| `output_dir` (audio) | `data/audio` | Where TTS audio is saved |
| `output_dir` (subtitles) | `data/subtitles` | Where SRT files are saved |
| `output_dir` (bgm) | `data/bgm` | Where BGM is saved |
| `output_dir` (ai_videos) | `data/ai_videos` | Where AI videos are saved |
| `max_concurrent` | 2 | Max simultaneous video tasks |
| `clip_duration` | 3.0 | Seconds per image clip |
| `fps` | 30 | Frames per second for output video |

## Free API Tiers Reference

| Service | Free Limit | Setup |
|---------|-----------|-------|
| Edge TTS | Unlimited | None (built-in) |
| Gemini 2.0 Flash | 15 req/min, 1500/day | `GEMINI_API_KEY` |
| HuggingFace Inference | 1000 req/day | `HF_API_KEY` |
| HuggingFace MusicGen | 1000 req/day | `HF_API_KEY` |
| Ollama (local) | Unlimited | `OLLAMA_BASE_URL`, `OLLAMA_MODEL` |
| ffmpeg (local) | Unlimited | Install binary |

## Future Enhancements

- [ ] Stock footage search (Pexels/Pixabay APIs)
- [ ] Whisper-based accurate subtitles (requires GPU)
- [ ] More TTS providers (ElevenLabs, Azure Speech)
- [ ] Video transitions (fade, slide)
- [ ] Custom fonts for subtitles
- [ ] Webhook notifications on completion
- [ ] Video templates/styles
