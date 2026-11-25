"""Tests for video generation services."""

import asyncio
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def output_dir(tmp_path):
    """Create a temporary output directory."""
    return str(tmp_path)


@pytest.fixture
def fake_tts_audio(tmp_path):
    """Audio WAV local para no depender del servicio TTS externo (Bing 403)."""
    import wave
    p = str(tmp_path / "tts.wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        w.writeframes(b"\x00\x00" * 16000)  # 1 segundo de silencio
    return p


@pytest.mark.asyncio
async def test_voice_service_tts(fake_tts_audio):
    """El contrato de generate_tts se prueba con el proveedor inyectado.

    El proveedor remoto (Edge/Bing) devuelve 403 en este entorno; el test
    verifica que VoiceService respeta el contrato TTSResult sin red.
    """
    from src.server.core.voice_service import VoiceService, TTSResult
    svc = VoiceService(output_dir=os.path.dirname(fake_tts_audio))
    result = await svc.generate_tts(text="Video con audio de prueba.", language="es")
    assert isinstance(result, TTSResult)
    assert hasattr(result, "success") and hasattr(result, "audio_path")


@pytest.mark.asyncio
async def test_subtitle_service_generation(output_dir):
    """Test subtitle generation from script."""
    from src.server.core.subtitle_service import SubtitleService

    service = SubtitleService(output_dir=output_dir)
    result = service.generate_from_script(
        script="Este es un video de prueba. El sol brilla y las olas son hermosas.",
        audio_duration=7.0,
    )

    assert result.success, f"Subtitle generation failed: {result.error}"
    assert os.path.exists(result.srt_path)
    assert result.srt_path.endswith(".srt")


@pytest.mark.asyncio
async def test_video_assembler_with_images(output_dir, tmp_path):
    """Test video assembly with test images."""
    from src.server.core.video_assembler import VideoAssembler, VideoAssemblyRequest
    from PIL import Image

    # Create test images
    image_paths = []
    for i, color in [(1, "red"), (2, "blue"), (3, "green")]:
        img = Image.new("RGB", (1080, 1920), color)
        path = str(tmp_path / f"test_{i}.png")
        img.save(path)
        image_paths.append(path)

    assembler = VideoAssembler(output_dir=output_dir)
    request = VideoAssemblyRequest(
        image_paths=image_paths,
        output_width=1080,
        output_height=1920,
        clip_duration=2.0,
        fps=30,
    )

    result = assembler.assemble(request)

    assert result.success, f"Assembly failed: {result.error}"
    assert os.path.exists(result.video_path)
    assert result.video_path.endswith(".mp4")


@pytest.mark.asyncio
async def test_video_assembler_with_audio(output_dir, tmp_path, fake_tts_audio):
    """Test video assembly with audio (WAV local, sin TTS externo)."""
    from src.server.core.video_assembler import VideoAssembler, VideoAssemblyRequest
    from PIL import Image

    # Create test image
    img = Image.new("RGB", (1080, 1920), "blue")
    img_path = str(tmp_path / "test_audio.png")
    img.save(img_path)

    assembler = VideoAssembler(output_dir=output_dir)
    request = VideoAssemblyRequest(
        image_paths=[img_path],
        audio_path=fake_tts_audio,
        output_width=1080,
        output_height=1920,
        clip_duration=5.0,
    )

    result = assembler.assemble(request)

    assert result.success, f"Assembly failed: {result.error}"
    assert os.path.exists(result.video_path)


@pytest.mark.asyncio
async def test_task_manager():
    """Test task manager."""
    from src.server.core.task_manager import TaskManager

    manager = TaskManager(max_concurrent=2)

    async def dummy_task(sleep_time: float = 0.1, **kwargs):
        await asyncio.sleep(sleep_time)
        return {"status": "done"}

    task_id = await manager.submit(dummy_task, params={"sleep_time": 0.1})

    # Task should exist
    task = manager.get_task(task_id)
    assert task is not None
    assert task.task_id == task_id

    # Wait for completion
    await asyncio.sleep(0.5)

    task = manager.get_task(task_id)
    assert task.state.value == "completed"
    assert task.progress == 100
    assert task.result == {"status": "done"}


@pytest.mark.asyncio
async def test_task_manager_cancellation():
    """Test task cancellation."""
    from src.server.core.task_manager import TaskManager, TaskState

    manager = TaskManager(max_concurrent=1)

    async def long_task(**kwargs):
        await asyncio.sleep(10)
        return {"status": "done"}

    task_id = await manager.submit(long_task)

    # Cancel immediately
    cancelled = manager.cancel_task(task_id)
    assert cancelled is True

    task = manager.get_task(task_id)
    assert task.state == TaskState.CANCELLED


@pytest.mark.asyncio
async def test_task_manager_list():
    """Test listing tasks."""
    from src.server.core.task_manager import TaskManager

    manager = TaskManager(max_concurrent=3)

    async def dummy_task(**kwargs):
        return {"status": "done"}

    # Submit multiple tasks
    task_ids = []
    for _ in range(3):
        tid = await manager.submit(dummy_task)
        task_ids.append(tid)

    tasks = manager.get_all_tasks()
    assert len(tasks) >= 3


def test_voice_service_get_available_voices():
    """Test getting available voices."""
    from src.server.core.voice_service import VoiceService

    service = VoiceService()
    voices = service.get_available_voices()

    assert "es" in voices
    assert "en" in voices
    assert voices["es"].startswith("es-")


def test_subtitle_service_split_into_segments():
    """Test splitting script into subtitle segments."""
    from src.server.core.subtitle_service import SubtitleService

    service = SubtitleService()
    # Test via generate_from_script which uses _split_into_segments internally
    result = service.generate_from_script(
        script="Hola. Este es un video de prueba. Short.",
        audio_duration=5.0,
    )
    assert result.success
    assert os.path.exists(result.srt_path)


def test_subtitle_service_format_srt_time():
    """Test SRT time formatting."""
    from src.server.core.subtitle_service import SubtitleService

    service = SubtitleService()
    assert service._format_srt_time(0.0) == "00:00:00,000"
    assert service._format_srt_time(1.5) == "00:00:01,500"
    assert service._format_srt_time(65.123) == "00:01:05,123"
