import uuid
from abc import ABC, abstractmethod
from typing import Optional

from task_service.domain.task import Task, TaskStatus


class ITaskRepository(ABC):
    @abstractmethod
    async def save(self, task: Task) -> None: ...

    @abstractmethod
    async def get_by_id(self, task_id: uuid.UUID) -> Optional[Task]: ...

    @abstractmethod
    async def list_by_status(
        self,
        status: Optional[TaskStatus],
        offset: int,
        limit: int,
    ) -> tuple[list[Task], int]: ...
