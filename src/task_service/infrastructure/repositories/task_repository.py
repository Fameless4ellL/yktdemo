import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from task_service.domain.repositories import ITaskRepository
from task_service.domain.task import Task, TaskStatus
from task_service.infrastructure.db.models import TaskModel


def _to_domain(row: TaskModel) -> Task:
    return Task(
        id=row.id,
        title=row.title,
        status=TaskStatus(row.status),
        result=row.result,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_model(task: Task) -> dict:
    return {
        "id": task.id,
        "title": task.title,
        "status": task.status.value,
        "result": task.result,
        "created_at": task.created_at,
        "updated_at": task.updated_at,
    }


class SqlAlchemyTaskRepository(ITaskRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, task: Task) -> None:
        row = await self._session.get(TaskModel, task.id)
        if row is None:
            row = TaskModel(**_to_model(task))
            self._session.add(row)
        else:
            for key, value in _to_model(task).items():
                setattr(row, key, value)
        await self._session.commit()

    async def get_by_id(self, task_id: uuid.UUID) -> Optional[Task]:
        row = await self._session.get(TaskModel, task_id)
        return _to_domain(row) if row else None

    async def list_by_status(
        self,
        status: Optional[TaskStatus],
        offset: int,
        limit: int,
    ) -> tuple[list[Task], int]:
        query = select(TaskModel)
        count_query = select(func.count()).select_from(TaskModel)

        if status is not None:
            query = query.where(TaskModel.status == status.value)
            count_query = count_query.where(TaskModel.status == status.value)

        total_result = await self._session.execute(count_query)
        total = total_result.scalar_one()

        result = await self._session.execute(
            query.order_by(TaskModel.created_at.desc()).offset(offset).limit(limit)
        )
        rows = result.scalars().all()
        return [_to_domain(r) for r in rows], total
