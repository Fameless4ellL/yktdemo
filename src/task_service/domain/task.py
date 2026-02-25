"""
Domain layer: Task aggregate, value objects, domain exceptions.
Pure Python, no framework dependencies.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


class TaskStatus(str, Enum):
    NEW = "new"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class DomainError(Exception):
    """Base domain exception."""


class TaskNotFoundError(DomainError):
    def __init__(self, task_id: uuid.UUID) -> None:
        super().__init__(f"Task {task_id} not found")
        self.task_id = task_id


class InvalidStatusTransitionError(DomainError):
    def __init__(self, from_status: TaskStatus, to_status: TaskStatus) -> None:
        super().__init__(f"Cannot transition from {from_status} to {to_status}")


# Allowed
_TRANSITIONS: dict[TaskStatus, set[TaskStatus]] = {
    TaskStatus.NEW: {TaskStatus.PROCESSING},
    TaskStatus.PROCESSING: {TaskStatus.DONE, TaskStatus.FAILED},
    TaskStatus.DONE: set(),
    TaskStatus.FAILED: set(),
}


class Task:
    """Task aggregate root"""

    def __init__(
        self,
        *,
        id: uuid.UUID,
        title: str,
        status: TaskStatus = TaskStatus.NEW,
        result: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ) -> None:
        self.id = id
        self.title = title
        self.status = status
        self.result = result
        self.created_at = created_at or datetime.now(timezone.utc)
        self.updated_at = updated_at or datetime.now(timezone.utc)

    @classmethod
    def create(cls, title: str) -> "Task":
        return cls(id=uuid.uuid4(), title=title)

    def start_processing(self) -> None:
        self._transition_to(TaskStatus.PROCESSING)

    def complete(self) -> None:
        self._transition_to(TaskStatus.DONE)
        self.result = "success"
        self.updated_at = datetime.now(timezone.utc)

    def fail(self) -> None:
        self._transition_to(TaskStatus.FAILED)
        self.result = "error"
        self.updated_at = datetime.now(timezone.utc)

    def process(self) -> None:
        if len(self.title) % 2 == 0:
            self.complete()
        else:
            self.fail()

    def _transition_to(self, new_status: TaskStatus) -> None:
        allowed = _TRANSITIONS.get(self.status, set())
        if new_status not in allowed:
            raise InvalidStatusTransitionError(self.status, new_status)
        self.status = new_status
        self.updated_at = datetime.now(timezone.utc)
