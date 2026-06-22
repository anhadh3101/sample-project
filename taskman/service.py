"""Business logic for managing tasks."""

from __future__ import annotations

from typing import List, Optional

from .models import Task
from .storage import Store


class TaskNotFound(Exception):
    """Raised when a task id does not exist."""


class DependencyCycle(Exception):
    """Raised when adding a dependency would create a cycle."""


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

    def add_dependency(self, task_id: int, dep_id: int) -> Task:
        if task_id == dep_id:
            raise DependencyCycle("a task cannot depend on itself")
        tasks = self.store.load()
        task = _find(tasks, task_id)
        if task is None:
            raise TaskNotFound(f"no task with id {task_id}")
        dep = _find(tasks, dep_id)
        if dep is None:
            raise TaskNotFound(f"no dependency task with id {dep_id}")
        if _depends_on_transitively(tasks, dep_id, task_id):
            raise DependencyCycle(
                f"task {dep_id} already depends on {task_id}; adding the reverse would create a cycle"
            )
        if dep_id not in task.depends_on:
            task.depends_on.append(dep_id)
            self.store.save(tasks)
        return task

    def remove_dependency(self, task_id: int, dep_id: int) -> Task:
        tasks = self.store.load()
        task = _find(tasks, task_id)
        if task is None:
            raise TaskNotFound(f"no task with id {task_id}")
        if dep_id not in task.depends_on:
            raise TaskNotFound(f"task {task_id} does not depend on {dep_id}")
        task.depends_on.remove(dep_id)
        self.store.save(tasks)
        return task


def _find(tasks: List[Task], task_id: int) -> Optional[Task]:
    for t in tasks:
        if t.id == task_id:
            return t
    return None


def _depends_on_transitively(tasks: List[Task], start_id: int, target_id: int) -> bool:
    visited: set = set()
    stack = [start_id]
    while stack:
        current_id = stack.pop()
        if current_id in visited:
            continue
        visited.add(current_id)
        node = _find(tasks, current_id)
        if node is None:
            continue
        for dep in node.depends_on:
            if dep == target_id:
                return True
            stack.append(dep)
    return False
