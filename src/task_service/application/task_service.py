import uuid
from dataclasses import dataclass
from typing import Optional

from task_service.domain.repositories import ITaskRepository
from task_service.domain.task import Task, TaskNotFoundError, TaskStatus


@dataclass(frozen=True)
class CreateTask:
    title: str


@dataclass(frozen=True)
class TaskD:
    id: uuid.UUID
    title: str
    status: str
    result: Optional[str]
    created_at: str
    updated_at: str

    @classmethod
    def from_domain(cls, task: Task) -> "TaskD":
        return cls(
            id=task.id,
            title=task.title,
            status=task.status.value,
            result=task.result,
            created_at=task.created_at.isoformat(),
            updated_at=task.updated_at.isoformat(),
        )


@dataclass(frozen=True)
class Tasks:
    items: list[TaskD]
    total: int
    offset: int
    limit: int


class TaskService:
    def __init__(self, repository: ITaskRepository) -> None:
        self._repo = repository

    async def create_task(self, dto: CreateTask) -> TaskD:
        task = Task.create(title=dto.title)
        await self._repo.save(task)
        return TaskD.from_domain(task)

    async def get_task(self, task_id: uuid.UUID) -> TaskD:
        task = await self._repo.get_by_id(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return TaskD.from_domain(task)

    async def list_tasks(
        self,
        status: Optional[TaskStatus],
        offset: int,
        limit: int,
    ) -> Tasks:
        items, total = await self._repo.list_by_status(status, offset, limit)
        return Tasks(
            items=[TaskD.from_domain(t) for t in items],
            total=total,
            offset=offset,
            limit=limit,
        )
