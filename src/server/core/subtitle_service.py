"""Subtitle service for video caption generation."""

import logging
import os
import re
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class SubtitleResult:
    """Result of subtitle generation."""
    success: bool
    srt_path: str = ""
    error: str = ""


class SubtitleService:
    """Service for generating video subtitles."""

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or "/home/jonathanh/proyectos/mis-redes-sociales/data/subtitles"
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_from_script(
        self,
        script: str,
        audio_duration: float,
        output_path: str = None,
        max_chars_per_line: int = 40,
        max_lines: int = 2,
    ) -> SubtitleResult:
        """Generate SRT subtitles from a video script.

        Distributes script text evenly across the audio duration.

        Args:
            script: Video narration script
            audio_duration: Duration of the audio in seconds
            output_path: Path to save SRT file
            max_chars_per_line: Maximum characters per subtitle line
            max_lines: Maximum lines per subtitle

        Returns:
            SubtitleResult with SRT path
        """
        try:
            if not output_path:
                import hashlib
                import time
                content_hash = hashlib.md5(f"{script}{time.time()}".encode()).hexdigest()[:12]
                output_path = os.path.join(self.output_dir, f"{content_hash}.srt")

            # Split script into chunks
            chunks = self._split_script_into_chunks(
                script,
                max_chars_per_line=max_chars_per_line,
                max_lines=max_lines,
            )

            if not chunks:
                return SubtitleResult(success=False, error="No subtitle chunks generated")

            # Calculate time per chunk
            time_per_chunk = audio_duration / len(chunks)

            srt_content = ""
            for i, chunk in enumerate(chunks, 1):
                start_time = self._format_srt_time((i - 1) * time_per_chunk)
                end_time = self._format_srt_time(i * time_per_chunk)

                srt_content += f"{i}\n"
                srt_content += f"{start_time} --> {end_time}\n"
                srt_content += f"{chunk}\n\n"

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(srt_content.strip())

            logger.info(f"Subtitles generated: {output_path} ({len(chunks)} chunks)")

            return SubtitleResult(success=True, srt_path=output_path)

        except Exception as e:
            logger.error(f"Subtitle generation failed: {e}")
            return SubtitleResult(success=False, error=str(e))

    def generate_from_srt_file(self, srt_path: str) -> SubtitleResult:
        """Validate and return existing SRT file."""
        if os.path.exists(srt_path):
            return SubtitleResult(success=True, srt_path=srt_path)
        return SubtitleResult(success=False, error=f"SRT file not found: {srt_path}")

    def burn_subtitles_into_video(
        self,
        video_path: str,
        srt_path: str,
        output_path: str = None,
        font_size: int = 24,
        font_color: str = "white",
        border_color: str = "black",
        position: str = "bottom",
    ) -> str:
        """Burn subtitles into video using ffmpeg.

        Args:
            video_path: Path to input video
            srt_path: Path to SRT file
            output_path: Path to output video
            font_size: Font size for subtitles
            font_color: Font color
            border_color: Border/shadow color
            position: Subtitle position (bottom, top, center)

        Returns:
            Path to output video with burned subtitles
        """
        try:
            if not output_path:
                base, ext = os.path.splitext(video_path)
                output_path = f"{base}_subtitled{ext}"

            # Position mapping for ffmpeg
            position_map = {
                "bottom": "MainVMargin=60",
                "top": "MainVMargin=40",
                "center": "MainVMargin=H/2",
            }
            margin = position_map.get(position, "MainVMargin=60")

            # Escape SRT path for ffmpeg filter
            srt_escaped = srt_path.replace("\\", "\\\\").replace(":", "\\:")

            filter_str = (
                f"subtitles='{srt_escaped}':force_style='"
                f"FontSize={font_size},PrimaryColour=&H00{font_color},"
                f"OutlineColour=&H00{border_color},{margin}'"
            )

            import subprocess
            cmd = [
                "ffmpeg", "-y", "-i", video_path,
                "-vf", filter_str,
                "-c:a", "copy",
                output_path,
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
            )

            if result.returncode != 0:
                logger.error(f"ffmpeg subtitle burn failed: {result.stderr}")
                return video_path  # Return original on failure

            return output_path

        except Exception as e:
            logger.error(f"Subtitle burn failed: {e}")
            return video_path

    def _split_script_into_chunks(
        self,
        script: str,
        max_chars_per_line: int = 40,
        max_lines: int = 2,
    ) -> list[str]:
        """Split script into subtitle chunks."""
        # Clean script
        script = script.strip()

        # Split by sentence-ending punctuation
        sentences = re.split(r'(?<=[.!?])\s+', script)

        chunks = []
        current_chunk = ""

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            # If adding this sentence exceeds limits, start new chunk
            test_chunk = f"{current_chunk} {sentence}".strip() if current_chunk else sentence

            if self._count_lines(test_chunk, max_chars_per_line) > max_lines:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                current_chunk = test_chunk

        # Add remaining chunk
        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks

    def _count_lines(self, text: str, max_chars_per_line: int) -> int:
        """Count how many lines text would take with given max chars per line."""
        if not text:
            return 0
        return -(-len(text) // max_chars_per_line)  # Ceiling division

    def _format_srt_time(self, seconds: float) -> str:
        """Format seconds as SRT time (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


# Singleton
_service: Optional[SubtitleService] = None


def get_subtitle_service() -> SubtitleService:
    """Get singleton subtitle service."""
    global _service
    if _service is None:
        _service = SubtitleService()
    return _service
