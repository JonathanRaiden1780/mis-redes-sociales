"""Task manager for async video generation with progress tracking."""

import asyncio
import logging
import os
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Optional

logger = logging.getLogger(__name__)


class TaskState(Enum):
    """Task execution states."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Task:
    """Represents an async task."""
    task_id: str
    state: TaskState = TaskState.PENDING
    progress: int = 0  # 0-100
    stage: str = ""
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    error: str = ""
    result: Any = None
    params: dict = field(default_factory=dict)
    _cancel_event: asyncio.Event = field(default_factory=asyncio.Event)

    @property
    def is_cancelled(self) -> bool:
        return self._cancel_event.is_set()

    @property
    def is_complete(self) -> bool:
        return self.state in (TaskState.COMPLETED, TaskState.FAILED, TaskState.CANCELLED)

    def cancel(self):
        self._cancel_event.set()
        self.state = TaskState.CANCELLED

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "state": self.state.value,
            "progress": self.progress,
            "stage": self.stage,
            "error": self.error,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "result": self.result,
        }


class TaskManager:
    """Manages async tasks with progress tracking."""

    def __init__(self, max_concurrent: int = 2):
        self._tasks: dict[str, Task] = {}
        self._max_concurrent = max_concurrent
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._lock = asyncio.Lock()

    async def submit(
        self,
        func: Callable,
        params: dict = None,
        task_id: str = None,
    ) -> str:
        """Submit a task for async execution.

        Args:
            func: Async function to execute
            params: Parameters for the function
            task_id: Optional task ID (auto-generated if not provided)

        Returns:
            Task ID
        """
        task_id = task_id or str(uuid.uuid4())

        task = Task(
            task_id=task_id,
            params=params or {},
        )
        self._tasks[task_id] = task

        # Start task in background
        asyncio.create_task(self._run_task(task, func, params or {}))

        return task_id

    async def _run_task(self, task: Task, func: Callable, params: dict):
        """Run a task with semaphore control."""
        async with self._semaphore:
            task.state = TaskState.PROCESSING
            task.stage = "starting"
            task.updated_at = time.time()

            try:
                # Inject task reference for progress updates
                params["_task"] = task
                result = await func(**params)
                task.result = result
                task.state = TaskState.COMPLETED
                task.progress = 100
                task.stage = "completed"

            except asyncio.CancelledError:
                task.state = TaskState.CANCELLED
                task.error = "Task was cancelled"

            except Exception as e:
                task.state = TaskState.FAILED
                task.error = str(e)
                logger.error(f"Task {task.task_id} failed: {e}")

            finally:
                task.updated_at = time.time()

    def get_task(self, task_id: str) -> Optional[Task]:
        """Get task by ID."""
        return self._tasks.get(task_id)

    def get_all_tasks(self, limit: int = 50) -> list[Task]:
        """Get all tasks, sorted by creation time (newest first)."""
        tasks = sorted(
            self._tasks.values(),
            key=lambda t: t.created_at,
            reverse=True,
        )
        return tasks[:limit]

    def cancel_task(self, task_id: str) -> bool:
        """Cancel a task."""
        task = self._tasks.get(task_id)
        if task and not task.is_complete:
            task.cancel()
            return True
        return False

    def cleanup_old_tasks(self, max_age_hours: int = 24):
        """Remove completed tasks older than specified hours."""
        cutoff = time.time() - (max_age_hours * 3600)
        to_remove = [
            tid for tid, task in self._tasks.items()
            if task.is_complete and task.updated_at < cutoff
        ]
        for tid in to_remove:
            del self._tasks[tid]


# Global task manager instance
_task_manager: Optional[TaskManager] = None


def get_task_manager() -> TaskManager:
    """Get global task manager instance."""
    global _task_manager
    if _task_manager is None:
        _task_manager = TaskManager(max_concurrent=2)
    return _task_manager
