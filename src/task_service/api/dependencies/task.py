from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from task_service.application.task_service import TaskService
from task_service.infrastructure.db.session import get_db_session
from task_service.infrastructure.repositories.task_repository import (
    SqlAlchemyTaskRepository,
)


async def get_task_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> AsyncGenerator[TaskService, None]:
    repo = SqlAlchemyTaskRepository(session)
    yield TaskService(repo)


TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]
