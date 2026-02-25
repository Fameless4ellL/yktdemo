import uuid
from typing import Annotated, Optional

from fastapi import APIRouter, HTTPException, Query, status

from task_service.api.dependencies.task import TaskServiceDep
from task_service.api.v1.schemas import (
    CreateTaskRequest,
    TaskResponse,
    TasksResponse,
)
from task_service.application.task_service import CreateTask
from task_service.domain.task import TaskNotFoundError, TaskStatus
from task_service.infrastructure.queue.worker import enqueue_task

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    body: CreateTaskRequest,
    service: TaskServiceDep,
) -> TaskResponse:
    t = CreateTask(title=body.title)
    task = await service.create_task(t)

    await enqueue_task(task.id)

    return TaskResponse(**task.__dict__)


@router.get("/", response_model=TasksResponse)
async def list_tasks(
    service: TaskServiceDep,
    status: Optional[TaskStatus] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
) -> TasksResponse:
    tasks = await service.list_tasks(
        status=status,
        offset=offset,
        limit=limit,
    )
    return TasksResponse(
        items=[TaskResponse(**t.__dict__) for t in tasks.items],
        total=tasks.total,
        offset=tasks.offset,
        limit=tasks.limit,
    )


@router.get("/{task_id}/", response_model=TaskResponse)
async def get_task(
    task_id: uuid.UUID,
    service: TaskServiceDep,
) -> TaskResponse:
    try:
        task_dto = await service.get_task(task_id)
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    return TaskResponse(**task_dto.__dict__)
