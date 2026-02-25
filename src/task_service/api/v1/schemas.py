import uuid
from typing import Optional

from pydantic import BaseModel, Field
from pydantic.config import ConfigDict


class CreateTaskRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    status: str
    result: Optional[str]
    created_at: str
    updated_at: str


class TasksResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    items: list[TaskResponse]
    total: int
    offset: int
    limit: int
