"""API endpoints for content generation with image and video support."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from src.server.core.content_generator import ContentGenerationService
from src.server.core.image_service import get_image_service
from src.server.core.video_service import get_video_service

router = APIRouter(prefix="/api/generate", tags=["generate"])


class GenerateRequest(BaseModel):
    """Request to generate content."""
    campaign_id: Optional[int] = None
    platform: str = "instagram"
    content_type: str = "image"  # image, video
    mode: str = "simple"  # simple, creative, manuscript, anchor
    prompt: Optional[str] = None
    reference_image: Optional[str] = None


class GenerateResponse(BaseModel):
    """Response from generation request."""
    success: bool
    content_id: Optional[int] = None
    task_id: Optional[str] = None
    status: str = "pending"
    message: str = ""
    fallback: bool = False
    image_url: Optional[str] = None
    video_url: Optional[str] = None


@router.post("/image", response_model=GenerateResponse)
async def generate_image(request: GenerateRequest) -> GenerateResponse:
    """Generate an image from a campaign's amplified prompt or direct prompt."""
    try:
        prompt = request.prompt
        reference_image = request.reference_image
        
        # Get prompt from campaign if no direct prompt provided
        if not prompt and request.campaign_id:
            from src.server.database import SessionLocal
            from src.server.models.database import Campaign, GeneratedContent
            
            db = SessionLocal()
            try:
                campaign = db.query(Campaign).filter(Campaign.id == request.campaign_id).first()
                if campaign:
                    prompt = campaign.amplified_prompt
            finally:
                db.close()
        
        if not prompt:
            raise HTTPException(status_code=400, detail="No prompt provided")
        
        # Try Agnes first
        service = ContentGenerationService()
        agnes_result = await service.generate_image(
            prompt=prompt,
            platform=request.platform,
            reference_image=reference_image,
        )
        
        if agnes_result.status == "completed" and agnes_result.result_url:
            return GenerateResponse(
                success=True,
                status="completed",
                message="Imagen generada con Agnes",
                fallback=False,
                image_url=agnes_result.result_url,
            )
        
        # Fallback: use Pollinations.ai with reference
        image_service = get_image_service()
        image_result = await image_service.generate(
            prompt=prompt,
            width=768 if request.platform in ("instagram", "tiktok") else 1024,
            height=1152 if request.platform in ("instagram", "tiktok") else 768,
            reference_image=reference_image,
        )
        
        if image_result.success:
            return GenerateResponse(
                success=True,
                status="completed",
                message="Imagen generada con Pollinations.ai",
                fallback=True,
                image_url=image_result.image_url,
            )
        
        return GenerateResponse(
            success=False,
            status="failed",
            message="No se pudo generar la imagen",
        )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/video", response_model=GenerateResponse)
async def generate_video(request: GenerateRequest) -> GenerateResponse:
    """Generate a video from a campaign's amplified prompt or direct prompt."""
    try:
        prompt = request.prompt
        reference_image = request.reference_image
        
        # Get prompt from campaign if no direct prompt provided
        if not prompt and request.campaign_id:
            from src.server.database import SessionLocal
            from src.server.models.database import Campaign
            
            db = SessionLocal()
            try:
                campaign = db.query(Campaign).filter(Campaign.id == request.campaign_id).first()
                if campaign:
                    prompt = campaign.amplified_prompt
            finally:
                db.close()
        
        if not prompt:
            raise HTTPException(status_code=400, detail="No prompt provided")
        
        # Generate video using ffmpeg from text prompt
        video_service = get_video_service()
        
        # First generate an image from the prompt, then convert to video
        image_service = get_image_service()
        image_result = await image_service.generate(
            prompt=prompt,
            width=768 if request.platform in ("instagram", "tiktok") else 1024,
            height=1152 if request.platform in ("instagram", "tiktok") else 768,
        )
        
        if not image_result.success:
            return GenerateResponse(
                success=False,
                status="failed",
                message="No se pudo generar la imagen base para el video",
            )
        
        # Get the full image path - fix: extract filename from URL
        image_filename = image_result.image_url.split("/")[-1]
        image_path = f"/home/jonathanh/proyectos/mis-redes-sociales/data/images/{image_filename}"
        
        # Generate video from image with reference
        video_result = await video_service.generate(
            image_path=image_path,
            text_overlay=request.prompt[:30] if request.prompt else "",
            duration=6,
            width=768 if request.platform in ("instagram", "tiktok") else 1024,
            height=1152 if request.platform in ("instagram", "tiktok") else 768,
            animation="zoom_in",
            reference_image=request.reference_image,
        )
        
        if video_result.success:
            return GenerateResponse(
                success=True,
                status="completed",
                message="Video generado exitosamente",
                fallback=True,
                video_url=video_result.video_url,
            )
        
        return GenerateResponse(
            success=False,
            status="failed",
            message="No se pudo generar el video",
        )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{task_id}")
async def get_generation_status(task_id: str) -> dict:
    """Check the status of a generation task."""
    try:
        service = ContentGenerationService()
        result = await service.get_content_status(task_id)
        return {
            "task_id": task_id,
            "status": result.status,
            "result_url": result.result_url,
            "metadata": result.metadata,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/content/{content_id}")
async def get_generated_content(content_id: int) -> dict:
    """Get a generated content by ID."""
    try:
        from src.server.database import SessionLocal
        from src.server.models.database import GeneratedContent
        
        db = SessionLocal()
        try:
            content = db.query(GeneratedContent).filter(GeneratedContent.id == content_id).first()
            if not content:
                raise HTTPException(status_code=404, detail="Content not found")
            
            return {
                "id": content.id,
                "campaign_id": content.campaign_id,
                "content_type": content.content_type,
                "platform": content.platform,
                "prompt": content.prompt,
                "status": content.status,
                "result_url": content.result_url,
                "metadata": content.metadata_json,
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/campaign/{campaign_id}")
async def get_campaign_content(campaign_id: int) -> dict:
    """Get all generated content for a campaign."""
    try:
        from src.server.database import SessionLocal
        from src.server.models.database import GeneratedContent
        
        db = SessionLocal()
        try:
            contents = db.query(GeneratedContent).filter(GeneratedContent.campaign_id == campaign_id).all()
            
            return {
                "campaign_id": campaign_id,
                "content": [
                    {
                        "id": c.id,
                        "type": c.content_type,
                        "platform": c.platform,
                        "status": c.status,
                        "url": c.result_url,
                    }
                    for c in contents
                ],
            }
        finally:
            db.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))