---
name: ai-video-generation
description: Build AI video pipelines with TTS, subtitles, and ffmpeg.
tags: [video, tts, ffmpeg, moviepy, edge-tts, subtitles, pipeline, async]
---

# AI Video Generation Pipeline

Build end-to-end video generation systems that transform text/scripts into publishable videos with audio, subtitles, and transitions.

## When to Use

- Generating videos from text prompts or scripts
- Adding video generation to existing applications
- Building social media content pipelines
- Integrating TTS (text-to-speech) with video
- Creating subtitle/caption systems
- Orchestrating async video processing tasks

## Core Architecture

```
Script/Topic → TTS Audio → Subtitles → Video Assembly → Final Video
                     ↓              ↓
              Edge TTS       SRT Generation
              (free)         (auto-timed)
```

## Key Components

### 1. Voice/TTS Service
- **Edge TTS** (default): Free, no API key, supports multiple languages
- Voice selection by language code
- Rate/volume adjustment
- Output: MP3 + duration metadata

### 2. Subtitle Service
- Auto-generate SRT from script
- Distribute timing evenly across audio duration
- Configurable max chars per line and max lines
- Burn subtitles into video via ffmpeg

### 3. Video Assembler
- Combine images/video clips into final video
- Resize and normalize to target resolution
- Add audio track (loop video if needed)
- Add text overlay
- Burn subtitles
- Support for transitions (fade, slide)

### 4. Task Manager
- Async task execution with semaphore control
- Progress tracking (0-100%)
- Stage reporting
- Cancellation support
- Optional persistence to database

## Implementation Patterns

### Pattern: Free TTS with Edge TTS
```python
import edge_tts

async def generate_tts(text, voice, output_path):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)
```

### Pattern: Video Assembly with ffmpeg
```bash
# Concatenate clips
ffmpeg -f concat -safe 0 -i clips.txt -c:v libx264 -pix_fmt yuv420p output.mp4

# Add audio
ffmpeg -i video.mp4 -i audio.mp3 -c:v copy -c:a aac -shortest output.mp4

# Burn subtitles
ffmpeg -i video.mp4 -vf "subtitles=subs.srt:force_style='FontSize=24'" output.mp4
```

### Pattern: Async Task with Progress
```python
async def video_pipeline(task: Task, **params):
    task.progress = 10
    task.stage = "generating_audio"
    audio = await generate_tts(...)
    
    task.progress = 40
    task.stage = "generating_subtitles"
    subtitles = generate_subtitles(...)
    
    task.progress = 70
    task.stage = "assembling_video"
    video = assemble_video(...)
    
    task.progress = 100
    task.stage = "completed"
```

## Common Pitfalls

### ffmpeg Not in PATH
- **Problem**: `ffmpeg: command not found` even when installed
- **Solution**: Download static build to `~/bin/ffmpeg` and add to PATH
- **Linux**: `curl -L https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz | tar -xJ --strip-components 2 -C /tmp/ && mkdir -p ~/bin && cp /tmp/ffmpeg-master-latest-linux64-gpl/bin/ffmpeg ~/bin/`

### Ollama API Incompatibility
- **Problem**: Ollama doesn't respond to `/v1/chat/completions` endpoint
- **Solution**: Use Ollama's native API (`/api/generate`, `/api/chat`) or use a different LLM provider
- **Workaround**: Pass `video_script` and `video_terms` explicitly to skip LLM generation

### Video Duration Mismatch
- **Problem**: Audio longer than video causes sync issues
- **Solution**: Loop video to match audio duration using `-stream_loop`

### Subtitle Timing
- **Problem**: Subtitles appear too fast or too slow
- **Solution**: Calculate timing based on word count and average speech rate (~2.5 words/second for Spanish)

## Integration with Social Media

### Instagram Reels / TikTok
- Aspect ratio: 9:16 (1080x1920)
- Duration: 15-60 seconds optimal
- Format: MP4 with H.264 + AAC

### YouTube Shorts
- Aspect ratio: 9:16 (1080x1920)
- Duration: Up to 60 seconds
- Format: MP4 with H.264 + AAC

### Facebook Feed
- Aspect ratio: 16:9 (1920x1080) or 1:1 (1080x1080)
- Format: MP4 with H.264 + AAC

## Environment Setup

### Required
- Python 3.11+
- ffmpeg (static build recommended)
- edge-tts: `pip install edge-tts`

### Optional
- moviepy: `pip install moviepy` (for advanced editing)
- imageio-ffmpeg: `pip install imageio-ffmpeg` (for imageio integration)
- Pillow: `pip install Pillow` (for image processing)

## References

- [MoneyPrinterTurbo Pipeline Study](references/moneyprinterturbo-pipeline.md) — Analysis of MPT's architecture and what to adapt
- [Edge TTS Voice List](references/edge-tts-voices.md) — Available voices by language
- [ffmpeg Video Assembly Patterns](references/ffmpeg-assembly.md) — Common ffmpeg commands for video assembly
