"""Router for video generation pipeline with AI enhancement."""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from src.server.core.task_manager import get_task_manager, TaskState
from src.server.core.voice_service import get_voice_service
from src.server.core.subtitle_service import get_subtitle_service
from src.server.core.video_assembler import (
    get_video_assembler,
    VideoAssemblyRequest,
)
from src.server.core.bgm_service import get_bgm_service
from src.server.core.script_enhancer import get_script_enhancer
from src.server.core.free_video_generator import get_free_video_generator
from src.server.core.video_history import get_video_history_service
from src.server.core.amplifier import amplify

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/videos", tags=["videos"])


class VideoGenerationRequest(BaseModel):
    """Request to generate a video from a topic."""
    # Input
    topic: str = Field(..., min_length=1, max_length=500, description="Topic or idea for the video")
    script: str = Field("", description="Optional custom script (auto-generated if empty)")

    # AI Enhancement
    enhance_script: bool = Field(True, description="Use AI to enhance the script")
    script_tone: str = Field("engaging", description="Tone: engaging, professional, casual")
    script_style: str = Field("social_media", description="Style: social_media, tutorial, storytelling")

    # Voice settings
    voice_name: str = Field("", description="Edge TTS voice name (auto-detected if empty)")
    language: str = Field("es", description="Language code for TTS")
    voice_rate: str = Field("+0%", description="Voice speed adjustment")

    # Video settings
    aspect_ratio: str = Field("9:16", description="Video aspect ratio (9:16, 16:9, 1:1)")
    clip_duration: float = Field(3.0, ge=1, le=10, description="Duration per clip in seconds")

    # BGM
    bgm_enabled: bool = Field(False, description="Add background music")
    bgm_prompt: str = Field("upbeat summer pop", description="BGM style description")
    bgm_volume: float = Field(0.2, ge=0.0, le=1.0, description="BGM volume")

    # AI video generation
    use_ai_video: bool = Field(False, description="Use AI to generate video clips")

    # Style
    text_overlay: str = Field("", description="Optional text overlay on video")
    generate_subtitles: bool = Field(True, description="Whether to generate subtitles")

    # Mode
    use_amplifier: bool = Field(True, description="Use amplifier to enhance the prompt")
    images: list[str] = Field(default_factory=list, description="Optional image paths to use")


class VideoResponse(BaseModel):
    """Response with task ID for tracking."""
    task_id: str
    message: str = "Video generation started"


class VideoStatusResponse(BaseModel):
    """Task status response."""
    task_id: str
    state: str
    progress: int
    stage: str
    error: str = ""
    result: Optional[dict] = None


@router.post("/generate", response_model=VideoResponse)
async def generate_video(request: VideoGenerationRequest):
    """Start video generation from a topic.

    This endpoint starts an async video generation task and returns a task ID
    for tracking progress. The pipeline includes:
    1. Optional prompt amplification
    2. AI script enhancement (Gemini/Ollama)
    3. Text-to-speech audio generation
    4. Optional background music generation
    5. Optional AI video clip generation
    6. Subtitle generation
    7. Video assembly with clips/images
    """
    task_manager = get_task_manager()

    task_id = await task_manager.submit(
        func=_run_video_pipeline,
        params=request.model_dump(),
    )

    return VideoResponse(task_id=task_id)


@router.get("/status/{task_id}", response_model=VideoStatusResponse)
async def get_video_status(task_id: str):
    """Get the status of a video generation task."""
    task_manager = get_task_manager()
    task = task_manager.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return VideoStatusResponse(
        task_id=task.task_id,
        state=task.state.value,
        progress=task.progress,
        stage=task.stage,
        error=task.error,
        result=task.result,
    )


@router.get("/list")
async def list_videos():
    """List all video generation tasks."""
    task_manager = get_task_manager()
    tasks = task_manager.get_all_tasks()

    return {
        "tasks": [task.to_dict() for task in tasks],
        "total": len(tasks),
    }


@router.delete("/{task_id}")
async def cancel_video(task_id: str):
    """Cancel a video generation task."""
    task_manager = get_task_manager()

    if task_manager.cancel_task(task_id):
        return {"message": "Task cancelled"}

    raise HTTPException(status_code=400, detail="Task not found or already complete")


@router.get("/voices")
async def list_voices():
    """List available TTS voices."""
    voice_service = get_voice_service()
    voices = voice_service.get_available_voices()
    return {
        "voices": [
            {"code": k, "voice": v}
            for k, v in voices.items()
        ]
    }


@router.get("/models")
async def list_models():
    """List available AI models for script enhancement and video generation."""
    enhancer = get_script_enhancer()
    video_gen = get_free_video_generator()
    bgm_service = get_bgm_service()

    return {
        "script_enhancers": enhancer.get_available_models(),
        "video_generators": video_gen.get_available_models(),
        "bgm_sources": bgm_service.get_free_music_sources(),
    }


# Video history endpoints
@router.get("/history")
async def get_video_history(limit: int = 50, offset: int = 0, state: str = None):
    """Get video generation history."""
    history_service = get_video_history_service()
    records = history_service.get_all_records(limit=limit, offset=offset, state=state)
    return {"videos": records, "total": len(records)}


@router.get("/history/stats")
async def get_video_stats():
    """Get video generation statistics."""
    history_service = get_video_history_service()
    return history_service.get_stats()


@router.delete("/history/{task_id}")
async def delete_video_record(task_id: str):
    """Delete a video history record."""
    history_service = get_video_history_service()
    if history_service.delete_record(task_id):
        return {"message": "Record deleted"}
    raise HTTPException(status_code=404, detail="Record not found")


async def _run_video_pipeline(
    topic: str,
    script: str = "",
    enhance_script: bool = True,
    script_tone: str = "engaging",
    script_style: str = "social_media",
    voice_name: str = "",
    language: str = "es",
    voice_rate: str = "+0%",
    aspect_ratio: str = "9:16",
    clip_duration: float = 3.0,
    bgm_enabled: bool = False,
    bgm_prompt: str = "upbeat summer pop",
    bgm_volume: float = 0.2,
    use_ai_video: bool = False,
    text_overlay: str = "",
    generate_subtitles: bool = True,
    use_amplifier: bool = True,
    images: list[str] = None,
    _task=None,
) -> dict:
    """Run the complete video generation pipeline with AI enhancements."""
    voice_service = get_voice_service()
    subtitle_service = get_subtitle_service()
    video_assembler = get_video_assembler()
    bgm_service = get_bgm_service()
    script_enhancer = get_script_enhancer()
    free_video_gen = get_free_video_generator()
    history_service = get_video_history_service()

    result = {
        "topic": topic,
        "steps": [],
    }

    # Create history record
    history_record = history_service.create_record(
        task_id=_task.task_id,
        data={
            "topic": topic,
            "script": script,
            "aspect_ratio": aspect_ratio,
            "voice_name": voice_name,
            "language": language,
        },
    )

    try:
        # Step 1: Amplify prompt (optional)
        amplified_caption = topic
        if use_amplifier:
            _update_progress(_task, 3, "amplifying")
            try:
                amp_result = await amplify(topic)
                if amp_result.amplified_prompt:
                    amplified_caption = amp_result.amplified_prompt.caption or topic
                result["steps"].append({"step": "amplify", "success": True})
                if not script and amplified_caption:
                    script = amplified_caption
            except Exception as e:
                logger.warning(f"Amplifier failed, using raw topic: {e}")
                result["steps"].append({"step": "amplify", "success": False, "error": str(e)})

        # Step 2: AI script enhancement
        if enhance_script and script:
            _update_progress(_task, 10, "enhancing_script")
            enhance_result = await script_enhancer.enhance(
                script=script,
                tone=script_tone,
                style=script_style,
                max_duration=60,
            )
            if enhance_result.success:
                result["steps"].append({
                    "step": "script_enhancement",
                    "success": True,
                    "model_used": enhance_result.model_used,
                })
                result["ai_enhanced"] = True
                result["ai_model"] = enhance_result.model_used
                script = enhance_result.enhanced_script
            else:
                result["steps"].append({
                    "step": "script_enhancement",
                    "success": False,
                    "error": enhance_result.error,
                })

        # Update history with enhanced script
        history_service.update_record(
            _task.task_id,
            {"amplified_script": script, "ai_enhanced": result.get("ai_enhanced", False), "ai_model": result.get("ai_model", "")},
        )

        # Step 3: Generate TTS audio
        _update_progress(_task, 20, "generating_audio")

        if not script:
            script = f"Video sobre {topic}. Contenido generado automáticamente."

        tts_result = await voice_service.generate_tts(
            text=script,
            voice_name=voice_name if voice_name else "",
            language=language,
            rate=voice_rate,
        )

        if not tts_result.success:
            raise Exception(f"TTS generation failed: {tts_result.error}")

        result["steps"].append({
            "step": "tts",
            "success": True,
            "duration": tts_result.duration,
            "audio_path": tts_result.audio_path,
        })

        # Step 4: Generate background music
        audio_path = tts_result.audio_path
        if bgm_enabled:
            _update_progress(_task, 30, "generating_bgm")
            bgm_result = await bgm_service.generate_from_prompt(
                prompt=bgm_prompt,
                duration=int(tts_result.duration) + 5,
            )
            if bgm_result.success:
                # Mix BGM with voice
                mixed_path = bgm_service.mix_with_audio(
                    bgm_path=bgm_result.audio_path,
                    voice_path=tts_result.audio_path,
                    bgm_volume=bgm_volume,
                )
                if mixed_path != tts_result.audio_path:
                    audio_path = mixed_path
                    result["steps"].append({
                        "step": "bgm",
                        "success": True,
                        "bgm_path": bgm_result.audio_path,
                    })
                    history_service.update_record(_task.task_id, {"bgm_used": True, "bgm_prompt": bgm_prompt})
            else:
                result["steps"].append({
                    "step": "bgm",
                    "success": False,
                    "error": bgm_result.error,
                })

        # Step 5: Generate subtitles
        subtitle_path = ""
        if generate_subtitles:
            _update_progress(_task, 40, "generating_subtitles")

            sub_result = subtitle_service.generate_from_script(
                script=script,
                audio_duration=tts_result.duration,
            )

            if sub_result.success:
                subtitle_path = sub_result.srt_path
                result["steps"].append({
                    "step": "subtitles",
                    "success": True,
                    "subtitle_path": subtitle_path,
                })

        # Step 6: Generate AI video clips (optional)
        ai_video_paths = []
        if use_ai_video:
            _update_progress(_task, 50, "generating_ai_video")
            ai_result = await free_video_gen.generate_from_prompt(
                prompt=topic,
                duration=int(clip_duration),
                aspect_ratio=aspect_ratio,
            )
            if ai_result.success:
                ai_video_paths.append(ai_result.video_path)
                result["steps"].append({
                    "step": "ai_video",
                    "success": True,
                    "model_used": ai_result.model_used,
                })
            else:
                result["steps"].append({
                    "step": "ai_video",
                    "success": False,
                    "error": ai_result.error,
                })

        # Step 6b: Generate images with HuggingFace if no images provided
        if not images and not ai_video_paths:
            _update_progress(_task, 55, "generating_images")
            from src.server.core.image_generation_service import get_image_generation_service
            img_service = get_image_generation_service()
            w, h = _parse_aspect_ratio(aspect_ratio)
            img_result = await img_service.generate(
                prompt=f"{topic}, high quality, professional",
                width=w,
                height=h,
            )
            if img_result.success:
                images = [img_result.image_path]
                result["steps"].append({
                    "step": "image_generation",
                    "success": True,
                    "model_used": img_result.model_used,
                })
            else:
                # Fallback: placeholder will be created by assembler with topic text
                result["steps"].append({
                    "step": "image_generation",
                    "success": True,
                    "model_used": "placeholder",
                    "note": "Using placeholder - set HF_API_KEY for AI images"
                })

        # Step 7: Assemble video
        _update_progress(_task, 60, "assembling_video")

        width, height = _parse_aspect_ratio(aspect_ratio)

        # Use provided images, AI videos, or create placeholder
        image_paths = images if images else ai_video_paths

        assembly_request = VideoAssemblyRequest(
            image_paths=image_paths,
            audio_path=audio_path,
            subtitle_path=subtitle_path,
            script=script,
            output_width=width,
            output_height=height,
            clip_duration=clip_duration,
            text_overlay=text_overlay or topic,
            subtitle_font_size=28,
        )

        assembly_result = video_assembler.assemble(assembly_request)

        if not assembly_result.success:
            raise Exception(f"Video assembly failed: {assembly_result.error}")

        result["steps"].append({
            "step": "assembly",
            "success": True,
            "video_path": assembly_result.video_path,
            "video_url": assembly_result.video_url,
            "duration": assembly_result.duration,
        })

        _update_progress(_task, 100, "completed")

        # Update history record
        history_service.update_record(
            _task.task_id,
            {
                "state": "completed",
                "video_url": assembly_result.video_url,
                "video_path": assembly_result.video_path,
                "audio_path": audio_path,
                "subtitle_path": subtitle_path,
                "duration": assembly_result.duration,
            },
        )

        return {
            "video_url": assembly_result.video_url,
            "video_path": assembly_result.video_path,
            "duration": assembly_result.duration,
            "audio_duration": tts_result.duration,
            "script": script,
            "ai_enhanced": result.get("ai_enhanced", False),
            "ai_model": result.get("ai_model", ""),
            "steps": result["steps"],
        }

    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        history_service.update_record(_task.task_id, {"state": "failed", "error": str(e)})
        raise


def _update_progress(task, progress: int, stage: str):
    """Update task progress if task object is available."""
    if task:
        task.progress = progress
        task.stage = stage


def _parse_aspect_ratio(ratio: str) -> tuple[int, int]:
    """Parse aspect ratio string to width, height."""
    ratios = {
        "9:16": (1080, 1920),
        "16:9": (1920, 1080),
        "1:1": (1080, 1080),
        "4:5": (1080, 1350),
    }
    return ratios.get(ratio, (1080, 1920))
