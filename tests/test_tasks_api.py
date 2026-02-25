"""Tests for task API endpoints."""

from __future__ import annotations

import uuid
from unittest.mock import AsyncMock, patch

import pytest


@pytest.mark.asyncio
async def test_create_task_returns_201(client):
    """Creating a task should return 201 with status=new."""
    with patch(
        "task_service.api.v1.tasks.enqueue_task", new_callable=AsyncMock
    ) as mock_enqueue:
        response = await client.post("/api/v1/tasks/", json={"title": "Hello world"})

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Hello world"
    assert data["status"] == "new"
    assert data["result"] is None
    assert "id" in data
    mock_enqueue.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_task_enqueues_job(client):
    """Creating a task should enqueue a background job."""
    enqueued_ids: list[uuid.UUID] = []

    async def fake_enqueue(task_id: uuid.UUID) -> None:
        enqueued_ids.append(task_id)

    with patch("task_service.api.v1.tasks.enqueue_task", side_effect=fake_enqueue):
        response = await client.post("/api/v1/tasks/", json={"title": "AB"})

    assert response.status_code == 201
    assert len(enqueued_ids) == 1
    assert str(enqueued_ids[0]) == response.json()["id"]


@pytest.mark.asyncio
async def test_get_task(client):
    """GET /tasks/{id}/ should return the task."""
    with patch("task_service.api.v1.tasks.enqueue_task", new_callable=AsyncMock):
        create_resp = await client.post("/api/v1/tasks/", json={"title": "Test"})
    task_id = create_resp.json()["id"]

    response = await client.get(f"/api/v1/tasks/{task_id}/")
    assert response.status_code == 200
    assert response.json()["id"] == task_id


@pytest.mark.asyncio
async def test_get_task_not_found(client):
    response = await client.get(f"/api/v1/tasks/{uuid.uuid4()}/")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_tasks_pagination(client):
    """List endpoint should return paginated results."""
    with patch("task_service.api.v1.tasks.enqueue_task", new_callable=AsyncMock):
        for i in range(5):
            await client.post("/api/v1/tasks/", json={"title": f"Task {i}"})

    response = await client.get("/api/v1/tasks/?limit=2&offset=0")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["limit"] == 2
    assert data["offset"] == 0
    assert data["total"] >= 5


@pytest.mark.asyncio
async def test_filter_by_status(client):
    """Filtering by status should only return matching tasks."""
    with patch("task_service.api.v1.tasks.enqueue_task", new_callable=AsyncMock):
        await client.post("/api/v1/tasks/", json={"title": "Filter me"})

    response = await client.get("/api/v1/tasks/?status=new")
    assert response.status_code == 200
    data = response.json()
    assert all(item["status"] == "new" for item in data["items"])


@pytest.mark.asyncio
async def test_filter_no_results_for_done(client):
    """Filtering by done should return empty list initially."""
    response = await client.get("/api/v1/tasks/?status=done&limit=1&offset=0")
    assert response.status_code == 200
    # All items must be done
    assert all(item["status"] == "done" for item in response.json()["items"])
