"""Video history service with database persistence."""

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Boolean, JSON
from sqlalchemy.orm import Session

from src.server.database import Base, SessionLocal


logger = logging.getLogger(__name__)


class VideoRecord(Base):
    """Database model for video generation history."""
    __tablename__ = "video_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String, unique=True, index=True)
    campaign_id = Column(Integer, nullable=True)
    
    # Input
    topic = Column(String, default="")
    script = Column(Text, default="")
    amplified_script = Column(Text, default="")
    
    # Generation params
    aspect_ratio = Column(String, default="9:16")
    voice_name = Column(String, default="")
    language = Column(String, default="es")
    
    # Results
    video_url = Column(String, default="")
    video_path = Column(String, default="")
    audio_path = Column(String, default="")
    subtitle_path = Column(String, default="")
    duration = Column(Float, default=0.0)
    
    # Status
    state = Column(String, default="pending")  # pending, processing, completed, failed
    error = Column(Text, default="")
    
    # AI enhancements
    ai_enhanced = Column(Boolean, default=False)
    ai_model = Column(String, default="")
    bgm_used = Column(Boolean, default=False)
    bgm_prompt = Column(String, default="")
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    # Platform publishing
    published_platforms = Column(JSON, default=list)  # ["instagram", "tiktok"]
    publish_results = Column(JSON, default=dict)


class VideoHistoryService:
    """Service for managing video generation history."""

    def create_record(self, task_id: str, data: dict) -> VideoRecord:
        """Create a new video history record."""
        db = SessionLocal()
        try:
            record = VideoRecord(
                task_id=task_id,
                campaign_id=data.get("campaign_id"),
                topic=data.get("topic", ""),
                script=data.get("script", ""),
                amplified_script=data.get("amplified_script", ""),
                aspect_ratio=data.get("aspect_ratio", "9:16"),
                voice_name=data.get("voice_name", ""),
                language=data.get("language", "es"),
                state="pending",
            )
            db.add(record)
            db.commit()
            db.refresh(record)
            return record
        except Exception as e:
            logger.error(f"Failed to create video record: {e}")
            db.rollback()
            raise
        finally:
            db.close()

    def update_record(self, task_id: str, data: dict) -> Optional[VideoRecord]:
        """Update video history record."""
        db = SessionLocal()
        try:
            record = db.query(VideoRecord).filter(
                VideoRecord.task_id == task_id
            ).first()

            if record:
                for key, value in data.items():
                    if hasattr(record, key):
                        setattr(record, key, value)
                record.updated_at = datetime.utcnow()
                db.commit()
                db.refresh(record)
            return record
        except Exception as e:
            logger.error(f"Failed to update video record: {e}")
            db.rollback()
            return None
        finally:
            db.close()

    def get_record(self, task_id: str) -> Optional[dict]:
        """Get a single video record by task_id."""
        db = SessionLocal()
        try:
            record = db.query(VideoRecord).filter(
                VideoRecord.task_id == task_id
            ).first()
            if record:
                return self._to_dict(record)
            return None
        finally:
            db.close()

    def get_all_records(
        self,
        limit: int = 50,
        offset: int = 0,
        state: str = None,
        campaign_id: int = None,
    ) -> list[dict]:
        """Get video history records with filtering."""
        db = SessionLocal()
        try:
            query = db.query(VideoRecord)

            if state:
                query = query.filter(VideoRecord.state == state)
            if campaign_id:
                query = query.filter(VideoRecord.campaign_id == campaign_id)

            records = (
                query.order_by(VideoRecord.created_at.desc())
                .offset(offset)
                .limit(limit)
                .all()
            )
            return [self._to_dict(record) for record in records]
        finally:
            db.close()

    def delete_record(self, task_id: str) -> bool:
        """Delete a video record."""
        db = SessionLocal()
        try:
            record = db.query(VideoRecord).filter(
                VideoRecord.task_id == task_id
            ).first()
            if record:
                db.delete(record)
                db.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete video record: {e}")
            return False
        finally:
            db.close()

    def get_stats(self) -> dict:
        """Get video generation statistics."""
        db = SessionLocal()
        try:
            from sqlalchemy import func

            total = db.query(VideoRecord).count()
            completed = (
                db.query(VideoRecord)
                .filter(VideoRecord.state == "completed")
                .count()
            )
            failed = (
                db.query(VideoRecord)
                .filter(VideoRecord.state == "failed")
                .count()
            )
            total_duration = (
                db.query(func.sum(VideoRecord.duration))
                .filter(VideoRecord.state == "completed")
                .scalar() or 0
            )

            return {
                "total": total,
                "completed": completed,
                "failed": failed,
                "total_duration": round(total_duration, 1),
                "success_rate": round(completed / max(total, 1) * 100, 1),
            }
        finally:
            db.close()

    def _to_dict(self, record: VideoRecord) -> dict:
        """Convert record to dict."""
        return {
            "id": record.id,
            "task_id": record.task_id,
            "campaign_id": record.campaign_id,
            "topic": record.topic,
            "script": record.script,
            "amplified_script": record.amplified_script,
            "aspect_ratio": record.aspect_ratio,
            "voice_name": record.voice_name,
            "language": record.language,
            "video_url": record.video_url,
            "video_path": record.video_path,
            "audio_path": record.audio_path,
            "subtitle_path": record.subtitle_path,
            "duration": record.duration,
            "state": record.state,
            "error": record.error,
            "ai_enhanced": record.ai_enhanced,
            "ai_model": record.ai_model,
            "bgm_used": record.bgm_used,
            "bgm_prompt": record.bgm_prompt,
            "published_platforms": record.published_platforms or [],
            "publish_results": record.publish_results or {},
            "created_at": record.created_at.isoformat() if record.created_at else None,
            "updated_at": record.updated_at.isoformat() if record.updated_at else None,
        }


# Singleton
_service: Optional[VideoHistoryService] = None


def get_video_history_service() -> VideoHistoryService:
    """Get video history service singleton."""
    global _service
    if _service is None:
        _service = VideoHistoryService()
    return _service
