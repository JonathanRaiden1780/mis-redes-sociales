"""Video assembler service - combines clips, audio, and subtitles into final video."""

import logging
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class VideoAssemblyRequest:
    """Request to assemble a video."""
    # Input
    clip_paths: list[str] = field(default_factory=list)
    image_paths: list[str] = field(default_factory=list)
    audio_path: str = ""
    subtitle_path: str = ""
    script: str = ""

    # Output settings
    output_width: int = 1080
    output_height: int = 1920  # 9:16 portrait
    fps: int = 30
    clip_duration: float = 3.0  # seconds per clip/image
    transition: str = "none"  # none, fade, slide

    # Style
    bg_color: str = "black"
    subtitle_font_size: int = 28
    subtitle_font_color: str = "white"
    subtitle_bg_color: str = "black@0.5"
    subtitle_position: str = "bottom"  # bottom, top, center

    # Text overlay
    text_overlay: str = ""
    text_position: str = "center"  # center, top, bottom


@dataclass
class VideoAssemblyResult:
    """Result of video assembly."""
    success: bool
    video_path: str = ""
    video_url: str = ""
    duration: float = 0.0
    error: str = ""


class VideoAssembler:
    """Assembles video clips, audio, and subtitles into a final video."""

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or "/home/jonathanh/proyectos/mis-redes-sociales/data/videos"
        os.makedirs(self.output_dir, exist_ok=True)
        self.temp_dir = os.path.join(self.output_dir, ".temp")
        os.makedirs(self.temp_dir, exist_ok=True)

    def assemble(self, request: VideoAssemblyRequest, output_filename: str = None) -> VideoAssemblyResult:
        """Assemble video from components.

        Args:
            request: VideoAssemblyRequest with all components
            output_filename: Optional output filename

        Returns:
            VideoAssemblyResult with final video path
        """
        try:
            if not output_filename:
                import hashlib
                import time
                content_hash = hashlib.md5(
                    f"{request.script}{time.time()}".encode()
                ).hexdigest()[:12]
                output_filename = f"video_{content_hash}"

            output_path = os.path.join(self.output_dir, f"{output_filename}.mp4")

            # Determine source clips (video clips or images)
            source_paths = request.clip_paths or request.image_paths

            # Create placeholder if no images provided
            if not source_paths:
                placeholder_path = os.path.join(self.temp_dir, "placeholder.png")
                from PIL import Image, ImageDraw, ImageFont
                img = Image.new("RGB", (request.output_width, request.output_height), "#1a1a2e")
                draw = ImageDraw.Draw(img)
                try:
                    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
                except Exception:
                    font = ImageFont.load_default()
                text = request.text_overlay or "Video"
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (request.output_width - text_width) // 2
                y = (request.output_height - text_height) // 2
                draw.text((x, y), text, fill="white", font=font)
                img.save(placeholder_path)
                source_paths = [placeholder_path]

            # Step 1: Prepare clips (resize, normalize)
            prepared_clips = self._prepare_clips(
                source_paths,
                request.output_width,
                request.output_height,
                request.clip_duration,
                request.fps,
            )

            if not prepared_clips:
                return VideoAssemblyResult(success=False, error="Failed to prepare clips")

            # Step 2: Concatenate clips
            concatenated_path = self._concatenate_clips(prepared_clips, request.fps)

            if not concatenated_path:
                return VideoAssemblyResult(success=False, error="Failed to concatenate clips")

            # Step 3: Add audio if provided
            video_with_audio = concatenated_path
            if request.audio_path and os.path.exists(request.audio_path):
                video_with_audio = self._add_audio(
                    concatenated_path,
                    request.audio_path,
                    request.output_width,
                    request.output_height,
                )

            # Step 4: Add text overlay if provided
            video_with_text = video_with_audio
            if request.text_overlay:
                video_with_text = self._add_text_overlay(
                    video_with_audio,
                    request.text_overlay,
                    request.text_position,
                )

            # Step 5: Burn subtitles if provided
            final_video = video_with_text
            if request.subtitle_path and os.path.exists(request.subtitle_path):
                final_video = self._burn_subtitles(
                    video_with_text,
                    request.subtitle_path,
                    request.subtitle_font_size,
                    request.subtitle_font_color,
                    request.subtitle_position,
                )

            # Move to final output
            if final_video != output_path:
                shutil.move(final_video, output_path)

            # Get final duration
            duration = self._get_video_duration(output_path)

            # Cleanup temp files
            self._cleanup_temp_files(prepared_clips)
            if concatenated_path != output_path and os.path.exists(concatenated_path):
                os.remove(concatenated_path)

            logger.info(f"Video assembled: {output_path} (duration: {duration:.1f}s)")

            return VideoAssemblyResult(
                success=True,
                video_path=output_path,
                video_url=f"/videos/{output_filename}.mp4",
                duration=duration,
            )

        except Exception as e:
            logger.error(f"Video assembly failed: {e}")
            return VideoAssemblyResult(success=False, error=str(e))

    def _prepare_clips(
        self,
        source_paths: list[str],
        width: int,
        height: int,
        duration: float,
        fps: int,
    ) -> list[str]:
        """Prepare clips by resizing and normalizing."""
        prepared = []
        num_frames = int(duration * fps)

        for i, source_path in enumerate(source_paths):
            if not os.path.exists(source_path):
                logger.warning(f"Source not found: {source_path}")
                continue

            temp_output = os.path.join(self.temp_dir, f"clip_{i:04d}.mp4")

            try:
                # Check if source is image or video
                is_image = source_path.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.bmp'))

                if is_image:
                    # Convert image to video clip
                    cmd = [
                        "ffmpeg", "-y",
                        "-loop", "1",
                        "-i", source_path,
                        "-c:v", "libx264",
                        "-t", str(duration),
                        "-pix_fmt", "yuv420p",
                        "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2",
                        "-r", str(fps),
                        temp_output,
                    ]
                else:
                    # Resize video clip
                    cmd = [
                        "ffmpeg", "-y",
                        "-i", source_path,
                        "-c:v", "libx264",
                        "-pix_fmt", "yuv420p",
                        "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2",
                        "-r", str(fps),
                        "-t", str(duration),
                        temp_output,
                    ]

                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )

                if result.returncode == 0 and os.path.exists(temp_output):
                    prepared.append(temp_output)
                else:
                    logger.warning(f"Failed to prepare clip {i}: {result.stderr[:200]}")

            except Exception as e:
                logger.warning(f"Error preparing clip {i}: {e}")

        return prepared

    def _concatenate_clips(self, clip_paths: list[str], fps: int) -> Optional[str]:
        """Concatenate video clips using ffmpeg concat demuxer."""
        if not clip_paths:
            return None

        if len(clip_paths) == 1:
            return clip_paths[0]

        try:
            # Create concat list file
            concat_list = os.path.join(self.temp_dir, "concat_list.txt")
            with open(concat_list, "w", encoding="utf-8") as f:
                for clip_path in clip_paths:
                    # Escape single quotes in path
                    escaped = clip_path.replace("'", "'\\''")
                    f.write(f"file '{escaped}'\n")

            output_path = os.path.join(self.temp_dir, "concatenated.mp4")

            cmd = [
                "ffmpeg", "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", concat_list,
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-r", str(fps),
                output_path,
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
            )

            if result.returncode == 0 and os.path.exists(output_path):
                return output_path

            logger.error(f"Concat failed: {result.stderr[:300]}")
            return None

        except Exception as e:
            logger.error(f"Concat error: {e}")
            return None

    def _add_audio(
        self,
        video_path: str,
        audio_path: str,
        width: int,
        height: int,
    ) -> str:
        """Add audio to video, looping video if needed to match audio length."""
        try:
            output_path = os.path.join(self.temp_dir, "with_audio.mp4")

            # Get audio duration
            audio_duration = self._get_audio_duration(audio_path)
            video_duration = self._get_video_duration(video_path)

            if audio_duration > video_duration:
                # Loop video to match audio duration
                loops_needed = int(audio_duration / video_duration) + 1
                looped_path = os.path.join(self.temp_dir, "looped.mp4")

                cmd = [
                    "ffmpeg", "-y",
                    "-stream_loop", str(loops_needed - 1),
                    "-i", video_path,
                    "-c", "copy",
                    "-t", str(audio_duration),
                    looped_path,
                ]
                subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                video_path = looped_path

            cmd = [
                "ffmpeg", "-y",
                "-i", video_path,
                "-i", audio_path,
                "-c:v", "copy",
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest",
                output_path,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

            if result.returncode == 0 and os.path.exists(output_path):
                return output_path

            return video_path

        except Exception as e:
            logger.error(f"Add audio failed: {e}")
            return video_path

    def _add_text_overlay(self, video_path: str, text: str, position: str) -> str:
        """Add text overlay to video."""
        try:
            output_path = os.path.join(self.temp_dir, "with_text.mp4")

            # Position mapping
            y_position = {
                "top": "40",
                "center": "(h-text_h)/2",
                "bottom": "h-text_h-40",
            }.get(position, "(h-text_h)/2")

            # Escape text for ffmpeg
            escaped_text = text.replace(":", "\\:").replace("'", "'\\''")

            drawtext_filter = (
                f"drawtext=text='{escaped_text}':"
                f"fontcolor=white:fontsize=48:"
                f"x=(w-text_w)/2:y={y_position}:"
                f"box=1:boxcolor=black@0.6:boxborderw=10"
            )

            cmd = [
                "ffmpeg", "-y",
                "-i", video_path,
                "-vf", drawtext_filter,
                "-c:a", "copy",
                output_path,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

            if result.returncode == 0 and os.path.exists(output_path):
                return output_path

            return video_path

        except Exception as e:
            logger.error(f"Add text overlay failed: {e}")
            return video_path

    def _burn_subtitles(
        self,
        video_path: str,
        srt_path: str,
        font_size: int = 28,
        font_color: str = "white",
        position: str = "bottom",
    ) -> str:
        """Burn subtitles into video using ffmpeg."""
        try:
            output_path = os.path.join(self.temp_dir, "final.mp4")

            # Position margin
            margin = {
                "bottom": "60",
                "top": "40",
                "center": "H/2",
            }.get(position, "60")

            # Escape SRT path
            srt_escaped = srt_path.replace("\\", "\\\\").replace(":", "\\:")

            filter_str = (
                f"subtitles='{srt_escaped}':force_style='"
                f"FontSize={font_size},PrimaryColour=&H00{font_color},"
                f"OutlineColour=&H000000,Outline=1,Shadow=0,"
                f"Alignment=2,MarginV={margin}'"
            )

            cmd = [
                "ffmpeg", "-y",
                "-i", video_path,
                "-vf", filter_str,
                "-c:a", "copy",
                output_path,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

            if result.returncode == 0 and os.path.exists(output_path):
                return output_path

            logger.warning(f"Subtitle burn failed, returning without subtitles")
            return video_path

        except Exception as e:
            logger.error(f"Subtitle burn error: {e}")
            return video_path

    def _get_video_duration(self, video_path: str) -> float:
        """Get video duration in seconds."""
        try:
            result = subprocess.run(
                [
                    "ffprobe", "-v", "quiet",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    video_path,
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return float(result.stdout.strip())
        except Exception:
            return 0.0

    def _get_audio_duration(self, audio_path: str) -> float:
        """Get audio duration in seconds."""
        try:
            result = subprocess.run(
                [
                    "ffprobe", "-v", "quiet",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    audio_path,
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return float(result.stdout.strip())
        except Exception:
            return 0.0

    def _cleanup_temp_files(self, paths: list[str]):
        """Clean up temporary files."""
        for path in paths:
            try:
                if os.path.exists(path) and path.startswith(self.temp_dir):
                    os.remove(path)
            except Exception:
                pass


# Singleton
_assembler: Optional[VideoAssembler] = None


def get_video_assembler() -> VideoAssembler:
    """Get singleton video assembler."""
    global _assembler
    if _assembler is None:
        _assembler = VideoAssembler()
    return _assembler
