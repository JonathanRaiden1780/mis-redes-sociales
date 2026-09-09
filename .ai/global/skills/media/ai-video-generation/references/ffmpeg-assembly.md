# ffmpeg Video Assembly Patterns

Common ffmpeg commands for video generation pipelines, assembled from production use.

## Core Operations

### 1. Concatenate Video Clips
```bash
# Create concat list file
echo "file '/path/to/clip1.mp4'" > clips.txt
echo "file '/path/to/clip2.mp4'" >> clips.txt

# Concatenate with re-encoding
ffmpeg -y -f concat -safe 0 -i clips.txt \
  -c:v libx264 -pix_fmt yuv420p -r 30 \
  -movflags +faststart output.mp4
```

### 2. Convert Image to Video Clip
```bash
# Single image, 5 seconds, with padding for aspect ratio
ffmpeg -y -loop 1 -i image.png \
  -c:v libx264 -t 5 -pix_fmt yuv420p \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" \
  -r 30 clip.mp4
```

### 3. Add Audio to Video
```bash
# Replace audio (video determines length)
ffmpeg -y -i video.mp4 -i audio.mp3 \
  -c:v copy -c:a aac -b:a 192k \
  -map 0:v:0 -map 1:a:0 \
  -shortest output.mp4

# Loop video to match audio length
ffmpeg -y -stream_loop 2 -i video.mp4 -i audio.mp3 \
  -c:v copy -c:a aac -b:a 192k \
  -shortest output.mp4
```

### 4. Burn Subtitles into Video
```bash
# Basic subtitle burn
ffmpeg -y -i video.mp4 \
  -vf "subtitles=subs.srt:force_style='FontSize=28,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=1,MarginV=60'" \
  -c:a copy output.mp4

# Subtitles with background box
ffmpeg -y -i video.mp4 \
  -vf "subtitles=subs.srt:force_style='FontSize=24,PrimaryColour=&H00FFFFFF,BackColour=&H80000000,MarginV=40'" \
  -c:a copy output.mp4
```

### 5. Add Text Overlay (drawtext)
```bash
# Centered title
ffmpeg -y -i video.mp4 \
  -vf "drawtext=text='Mi Video':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.5" \
  -c:a copy output.mp4

# Bottom text with background
ffmpeg -y -i video.mp4 \
  -vf "drawtext=text='Caption':fontcolor=white:fontsize=36:x=(w-text_w)/2:y=h-text_h-40:box=1:boxcolor=black@0.6:boxborderw=10" \
  -c:a copy output.mp4
```

### 6. Resize and Pad Video
```bash
# Resize to 9:16 portrait with black padding
ffmpeg -y -i input.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black" \
  -c:a copy output.mp4

# Crop to 9:16 from center
ffmpeg -y -i input.mp4 \
  -vf "crop=ih*9/16:ih,scale=1080:1920" \
  -c:a copy output.mp4
```

## Multi-Step Pipeline

### Full Pipeline: Images → Video with Audio and Subtitles
```bash
# Step 1: Create video clips from images
for i in 1 2 3; do
  ffmpeg -y -loop 1 -i "img_$i.png" \
    -c:v libx264 -t 3 -pix_fmt yuv420p \
    -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" \
    -r 30 "clip_$i.mp4"
done

# Step 2: Create concat list
for i in 1 2 3; do echo "file 'clip_$i.mp4'"; done > clips.txt

# Step 3: Concatenate
ffmpeg -y -f concat -safe 0 -i clips.txt \
  -c:v libx264 -pix_fmt yuv420p -r 30 \
  concatenated.mp4

# Step 4: Add audio
ffmpeg -y -i concatenated.mp4 -i audio.mp3 \
  -c:v copy -c:a aac -b:a 192k \
  -shortest with_audio.mp4

# Step 5: Burn subtitles
ffmpeg -y -i with_audio.mp4 \
  -vf "subtitles=subs.srt:force_style='FontSize=28,MarginV=60'" \
  -c:a copy final.mp4
```

## Hardware Encoding (if available)

### NVIDIA NVENC
```bash
ffmpeg -y -i input.mp4 -c:v h264_nvenc -pix_fmt yuv420p output.mp4
```

### Intel QSV
```bash
ffmpeg -y -i input.mp4 -c:v h264_qsv -pix_fmt yuv420p output.mp4
```

### AMD AMF
```bash
ffmpeg -y -i input.mp4 -c:v h264_amf -pix_fmt yuv420p output.mp4
```

## Common Filters

| Filter | Purpose | Example |
|--------|---------|---------|
| `scale` | Resize video | `scale=1080:1920` |
| `pad` | Add padding | `pad=1080:1920:(ow-iw)/2:(oh-ih)/2` |
| `crop` | Crop video | `crop=ih*9/16:ih` |
| `drawtext` | Text overlay | `drawtext=text='Hello':x=10:y=10` |
| `subtitles` | Burn subtitles | `subtitles=file.srt` |
| `fade` | Fade in/out | `fade=t=in:st=0:d=1` |
| `xfade` | Transition between clips | `xfade=transition=fade:duration=1` |

## Troubleshooting

### "ffmpeg: command not found"
- Use static build: `~/bin/ffmpeg`
- Add to PATH: `export PATH="$HOME/bin:$PATH"`

### Poor Quality Output
- Increase bitrate: `-b:v 5M` for 1080p
- Use slower preset: `-preset slow` (libx264)
- Ensure pixel format: `-pix_fmt yuv420p`

### Audio Sync Issues
- Use `-shortest` to match shortest stream
- Ensure sample rate compatibility: `-ar 48000`

### Corrupted Output
- Always use `-movflags +faststart` for web playback
- Verify intermediate files before next step
