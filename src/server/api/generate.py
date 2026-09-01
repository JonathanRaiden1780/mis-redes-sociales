"""API endpoints for content generation with image support."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from src.server.core.content_generator import ContentGenerationService, GenerationConfig
from src.server.core.image_service import get_image_service

router = APIRouter(prefix="/api/generate", tags=["generate"])


class GenerateRequest(BaseModel):
    """Request to generate content."""
    campaign_id: int
    platform: str = "instagram"
    content_type: str = "image"  # image, video
    mode: str = "simple"  # simple, creative, manuscript, anchor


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
    """Generate an image from a campaign's amplified prompt."""
    try:
        from src.server.database import SessionLocal
        from src.server.models.database import Campaign, GeneratedContent
        
        db = SessionLocal()
        try:
            campaign = db.query(Campaign).filter(Campaign.id == request.campaign_id).first()
            if not campaign:
                raise HTTPException(status_code=404, detail="Campaign not found")
            
            # Try Agnes first
            service = ContentGenerationService()
            agnes_result = await service.generate_image(
                prompt=campaign.amplified_prompt,
                platform=request.platform,
            )
            
            if agnes_result.status == "completed":
                db_content = GeneratedContent(
                    campaign_id=request.campaign_id,
                    content_type="image",
                    platform=request.platform,
                    prompt=campaign.amplified_prompt,
                    status="completed",
                    result_url=agnes_result.result_url or "",
                    metadata_json={"provider": "agnes"},
                )
                db.add(db_content)
                db.commit()
                db.refresh(db_content)
                
                return GenerateResponse(
                    success=True,
                    content_id=db_content.id,
                    task_id=agnes_result.content_id,
                    status="completed",
                    message="Image generated successfully with Agnes",
                    fallback=False,
                    image_url=agnes_result.result_url,
                )
            
            # Fallback: use Pollinations.ai
            image_service = get_image_service()
            image_result = await image_service.generate(
                prompt=campaign.amplified_prompt,
                width=768 if request.platform in ("instagram", "tiktok") else 1024,
                height=1152 if request.platform in ("instagram", "tiktok") else 768,
            )
            
            if image_result.success:
                db_content = GeneratedContent(
                    campaign_id=request.campaign_id,
                    content_type="image",
                    platform=request.platform,
                    prompt=campaign.amplified_prompt,
                    status="completed",
                    result_url=image_result.image_url or "",
                    metadata_json={"provider": image_result.provider},
                )
                db.add(db_content)
                db.commit()
                db.refresh(db_content)
                
                return GenerateResponse(
                    success=True,
                    content_id=db_content.id,
                    task_id="",
                    status="completed",
                    message="Image generated with Pollinations.ai (free)",
                    fallback=True,
                    image_url=image_result.image_url,
                )
            
            return GenerateResponse(
                success=False,
                status="failed",
                message="Image generation failed",
            )
            
        finally:
            db.close()
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/video", response_model=GenerateResponse)
async def generate_video(request: GenerateRequest) -> GenerateResponse:
    """Generate a video from a campaign's amplified prompt."""
    try:
        from src.server.database import SessionLocal
        from src.server.models.database import Campaign, GeneratedContent
        
        db = SessionLocal()
        try:
            campaign = db.query(Campaign).filter(Campaign.id == request.campaign_id).first()
            if not campaign:
                raise HTTPException(status_code=404, detail="Campaign not found")
            
            service = ContentGenerationService()
            result = await service.generate_video(
                prompt=campaign.amplified_prompt,
                platform=request.platform,
                mode=request.mode,
            )
            
            db_content = GeneratedContent(
                campaign_id=request.campaign_id,
                content_type="video",
                platform=request.platform,
                prompt=campaign.amplified_prompt,
                status=result.status,
                result_url=result.result_url or "",
                metadata_json=result.metadata,
            )
            db.add(db_content)
            db.commit()
            db.refresh(db_content)
            
            return GenerateResponse(
                success=True,
                content_id=db_content.id,
                task_id=result.content_id,
                status=result.status,
                message=f"Video generado exitosamente ({request.mode})",
                fallback=result.metadata.get("fallback", False),
                video_url=result.result_url,
            )
        finally:
            db.close()
            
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