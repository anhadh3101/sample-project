"""Tests for the task service layer."""

import pytest

from taskman.service import TaskService, TaskNotFound
from taskman.storage import Store


@pytest.fixture
def service(tmp_path):
    return TaskService(Store(tmp_path / "tasks.json"))


def test_add_and_list(service):
    service.add("write tests")
    service.add("ship it")
    tasks = service.list_tasks()
    assert [t.title for t in tasks] == ["write tests", "ship it"]
    assert [t.id for t in tasks] == [1, 2]


def test_add_rejects_empty(service):
    with pytest.raises(ValueError):
        service.add("   ")


def test_complete(service):
    service.add("a task")
    completed = service.complete(1)
    assert completed.done is True
    assert service.list_tasks()[0].done is True


def test_complete_missing(service):
    with pytest.raises(TaskNotFound):
        service.complete(99)


def test_remove(service):
    service.add("keep")
    service.add("drop")
    service.remove(2)
    assert [t.title for t in service.list_tasks()] == ["keep"]


def test_remove_missing(service):
    with pytest.raises(TaskNotFound):
        service.remove(1)
