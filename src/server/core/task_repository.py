"""Task persistence for video generation tasks."""

import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import Column, String, Integer, Float, DateTime, Text

from src.server.database import Base, SessionLocal


logger = logging.getLogger(__name__)


class VideoTask(Base):
    """Database model for video generation tasks."""
    __tablename__ = "video_tasks"

    task_id = Column(String, primary_key=True, index=True)
    state = Column(String, default="pending")  # pending, processing, completed, failed, cancelled
    progress = Column(Integer, default=0)
    stage = Column(String, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    error = Column(Text, default="")
    result_video_url = Column(String, default="")
    result_video_path = Column(String, default="")
    result_duration = Column(Float, default=0.0)
    params = Column(Text, default="")  # JSON string of input parameters


class TaskRepository:
    """Repository for task persistence."""

    def save(self, task_data: dict) -> None:
        """Save or update task in database."""
        db = SessionLocal()
        try:
            task = db.query(VideoTask).filter(
                VideoTask.task_id == task_data["task_id"]
            ).first()

            if task:
                # Update existing
                for key, value in task_data.items():
                    if key == "params":
                        import json
                        task.params = json.dumps(value) if isinstance(value, dict) else str(value)
                    elif hasattr(task, key):
                        setattr(task, key, value)
                task.updated_at = datetime.utcnow()
            else:
                # Create new
                import json
                task = VideoTask(
                    task_id=task_data["task_id"],
                    state=task_data.get("state", "pending"),
                    progress=task_data.get("progress", 0),
                    stage=task_data.get("stage", ""),
                    error=task_data.get("error", ""),
                    params=json.dumps(task_data.get("params", {})),
                )
                if task_data.get("result"):
                    result = task_data["result"]
                    task.result_video_url = result.get("video_url", "")
                    task.result_video_path = result.get("video_path", "")
                    task.result_duration = result.get("duration", 0.0)

            db.add(task)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to save task: {e}")
            db.rollback()
        finally:
            db.close()

    def get(self, task_id: str) -> Optional[dict]:
        """Get task by ID."""
        db = SessionLocal()
        try:
            task = db.query(VideoTask).filter(VideoTask.task_id == task_id).first()
            if task:
                return self._to_dict(task)
            return None
        finally:
            db.close()

    def get_all(self, limit: int = 50) -> list[dict]:
        """Get all tasks, newest first."""
        db = SessionLocal()
        try:
            tasks = (
                db.query(VideoTask)
                .order_by(VideoTask.created_at.desc())
                .limit(limit)
                .all()
            )
            return [self._to_dict(task) for task in tasks]
        finally:
            db.close()

    def delete(self, task_id: str) -> bool:
        """Delete a task."""
        db = SessionLocal()
        try:
            task = db.query(VideoTask).filter(VideoTask.task_id == task_id).first()
            if task:
                db.delete(task)
                db.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete task: {e}")
            return False
        finally:
            db.close()

    def cleanup_old_tasks(self, max_age_hours: int = 24) -> int:
        """Remove completed tasks older than specified hours."""
        db = SessionLocal()
        try:
            cutoff = datetime.utcnow() - timedelta(hours=max_age_hours)
            tasks = (
                db.query(VideoTask)
                .filter(VideoTask.state.in_(["completed", "failed", "cancelled"]))
                .filter(VideoTask.updated_at < cutoff)
                .all()
            )
            count = len(tasks)
            for task in tasks:
                db.delete(task)
            db.commit()
            return count
        except Exception as e:
            logger.error(f"Failed to cleanup tasks: {e}")
            return 0
        finally:
            db.close()

    def _to_dict(self, task: VideoTask) -> dict:
        """Convert task ORM object to dict."""
        import json
        result = None
        if task.state == "completed":
            result = {
                "video_url": task.result_video_url,
                "video_path": task.result_video_path,
                "duration": task.result_duration,
            }
        return {
            "task_id": task.task_id,
            "state": task.state,
            "progress": task.progress,
            "stage": task.stage,
            "error": task.error,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "updated_at": task.updated_at.isoformat() if task.updated_at else None,
            "result": result,
        }


# Singleton
_repo: Optional[TaskRepository] = None


def get_task_repository() -> TaskRepository:
    """Get task repository singleton."""
    global _repo
    if _repo is None:
        _repo = TaskRepository()
    return _repo


# Import timedelta for cleanup
from datetime import timedelta
