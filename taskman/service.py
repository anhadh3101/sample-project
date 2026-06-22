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

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def list_tasks(self) -> List[Task]:
        return self.store.load()

    # ------------------------------------------------------------------
    # Core mutations
    # ------------------------------------------------------------------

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
        """Mark a task (or subtask) done.

        DEP-1 NOT enforced: dependencies are recorded but do not block
        completion here.  A caller can check task.depends_on themselves.
        """
        tasks = self.store.load()
        task = _find(tasks, task_id)
        if task is None:
            raise TaskNotFound(f"no task with id {task_id}")
        task.done = True
        self.store.save(tasks)
        return task

    def remove(self, task_id: int) -> None:
        tasks = self.store.load()
        if not _remove(tasks, task_id):
            raise TaskNotFound(f"no task with id {task_id}")
        self.store.save(tasks)

    # ------------------------------------------------------------------
    # Subtask mutations  (SUB-1)
    # ------------------------------------------------------------------

    def add_subtask(self, parent_id: int, title: str) -> Task:
        """Add a child task under an existing task."""
        title = title.strip()
        if not title:
            raise ValueError("title must not be empty")
        tasks = self.store.load()
        parent = _find(tasks, parent_id)
        if parent is None:
            raise TaskNotFound(f"no task with id {parent_id}")
        subtask = Task(id=self.store.next_id(tasks), title=title)
        parent.subtasks.append(subtask)
        self.store.save(tasks)
        return subtask

    # ------------------------------------------------------------------
    # Dependency mutations  (DEP-1 — storage only, no completion gate)
    # ------------------------------------------------------------------

    def add_dependency(self, task_id: int, dep_id: int) -> Task:
        """Record that task_id depends on dep_id.

        Raises DependencyCycle if dep_id already depends (transitively) on task_id.
        """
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
        """Remove a previously recorded dependency."""
        tasks = self.store.load()
        task = _find(tasks, task_id)
        if task is None:
            raise TaskNotFound(f"no task with id {task_id}")
        if dep_id not in task.depends_on:
            raise TaskNotFound(f"task {task_id} does not depend on {dep_id}")
        task.depends_on.remove(dep_id)
        self.store.save(tasks)
        return task


# ------------------------------------------------------------------
# Private helpers
# ------------------------------------------------------------------

def _find(tasks: List[Task], task_id: int) -> Optional[Task]:
    for t in tasks:
        if t.id == task_id:
            return t
        found = _find(t.subtasks, task_id)
        if found is not None:
            return found
    return None


def _remove(tasks: List[Task], task_id: int) -> bool:
    for i, t in enumerate(tasks):
        if t.id == task_id:
            tasks.pop(i)
            return True
        if _remove(t.subtasks, task_id):
            return True
    return False


def _depends_on_transitively(tasks: List[Task], start_id: int, target_id: int) -> bool:
    """Return True if start_id reaches target_id through depends_on edges."""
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
