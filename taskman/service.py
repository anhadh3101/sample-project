"""Business logic for managing tasks."""

from __future__ import annotations

from typing import List

from .models import Task
from .storage import Store


class TaskNotFound(Exception):
    """Raised when a task id does not exist."""


class TaskService:
    """High-level operations over the task list."""

    def __init__(self, store: Store) -> None:
        self.store = store

    def list_tasks(self) -> List[Task]:
        return self.store.load()

    def add(self, title: str) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("title must not be empty")
        tasks = self.store.load()
        task = Task(id=self.store.next_id(tasks), title=title)
        tasks.append(task)
        self.store.save(tasks)
        return task

    def complete(self, task_id: int) -> Task:
        tasks = self.store.load()
        for task in tasks:
            if task.id == task_id:
                task.done = True
                self.store.save(tasks)
                return task
        raise TaskNotFound(f"no task with id {task_id}")

    def remove(self, task_id: int) -> None:
        tasks = self.store.load()
        remaining = [t for t in tasks if t.id != task_id]
        if len(remaining) == len(tasks):
            raise TaskNotFound(f"no task with id {task_id}")
        self.store.save(remaining)
