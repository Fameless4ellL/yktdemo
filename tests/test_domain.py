"""Domain unit tests — no I/O."""

from __future__ import annotations

import pytest

from task_service.domain.task import InvalidStatusTransitionError, Task, TaskStatus


def test_task_create_defaults():
    task = Task.create(title="Hello")
    assert task.status == TaskStatus.NEW
    assert task.result is None


def test_even_title_completes():
    task = Task.create(title="AB")  # length 2 — even
    task.start_processing()
    task.process()
    assert task.status == TaskStatus.DONE
    assert task.result == "success"


def test_odd_title_fails():
    task = Task.create(title="ABC")  # length 3 — odd
    task.start_processing()
    task.process()
    assert task.status == TaskStatus.FAILED
    assert task.result == "error"


def test_invalid_transition_raises():
    task = Task.create(title="Hi")
    with pytest.raises(InvalidStatusTransitionError):
        task.complete()  # cannot go NEW → DONE directly


def test_no_double_processing():
    task = Task.create(title="Hi")
    task.start_processing()
    with pytest.raises(InvalidStatusTransitionError):
        task.start_processing()  # cannot go PROCESSING → PROCESSING
