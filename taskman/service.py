"""Business logic for managing tasks."""

from __future__ import annotations

from typing import List, Optional

from .models import Task, PRIORITY_RANK, parse_due_date
from .storage import Store

_SORT_KEYS = ("id", "priority", "due_date")


class TaskNotFound(Exception):
    """Raised when a task id does not exist."""


class InvalidFilter(Exception):
    """Raised for unknown filter or sort values."""


class TaskService:
    """High-level operations over the task list."""

    def __init__(self, store: Store) -> None:
        self.store = store

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def list_tasks(
        self,
        *,
        priority: Optional[str] = None,
        only_pending: bool = False,
        only_done: bool = False,
        only_overdue: bool = False,
        sort_by: str = "id",
        ascending: bool = True,
    ) -> List[Task]:
        """Return tasks with optional filtering and sorting.

        Args:
            priority:      keep only tasks with this priority level.
            only_pending:  keep only incomplete tasks.
            only_done:     keep only completed tasks.
            only_overdue:  keep only tasks whose due_date is in the past.
            sort_by:       one of 'id', 'priority', 'due_date'.
            ascending:     sort direction.
        """
        if sort_by not in _SORT_KEYS:
            raise InvalidFilter(f"sort_by must be one of {_SORT_KEYS}, got {sort_by!r}")

        tasks = self.store.load()

        if priority is not None:
            from .models import PRIORITIES
            if priority not in PRIORITIES:
                raise InvalidFilter(f"priority must be one of {PRIORITIES}")
            tasks = [t for t in tasks if t.priority == priority]

        if only_pending:
            tasks = [t for t in tasks if not t.done]
        elif only_done:
            tasks = [t for t in tasks if t.done]

        if only_overdue:
            tasks = [t for t in tasks if t.is_overdue]

        tasks = _sort_tasks(tasks, sort_by, ascending)
        return tasks

    def get_overdue(self) -> List[Task]:
        """Return all incomplete tasks whose due_date has passed."""
        return [t for t in self.store.load() if t.is_overdue]

    # ------------------------------------------------------------------
    # Mutations
    # ------------------------------------------------------------------

    def add(
        self,
        title: str,
        *,
        priority: str = "medium",
        due_date: Optional[str] = None,
    ) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("title must not be empty")

        parsed_due = parse_due_date(due_date) if due_date else None

        tasks = self.store.load()
        task = Task(
            id=self.store.next_id(tasks),
            title=title,
            priority=priority,
            due_date=parsed_due,
        )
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

    def update(
        self,
        task_id: int,
        *,
        title: Optional[str] = None,
        priority: Optional[str] = None,
        due_date: Optional[str] = None,
        clear_due_date: bool = False,
    ) -> Task:
        """Edit an existing task's title, priority, and/or due date.

        Args:
            task_id:        id of the task to modify.
            title:          new title (stripped); ignored if None.
            priority:       new priority; ignored if None.
            due_date:       new due date string (parsed); ignored if None.
            clear_due_date: set to True to remove the due date entirely.
        """
        tasks = self.store.load()
        for task in tasks:
            if task.id != task_id:
                continue

            if title is not None:
                stripped = title.strip()
                if not stripped:
                    raise ValueError("title must not be empty")
                task.title = stripped

            if priority is not None:
                from .models import PRIORITIES
                if priority not in PRIORITIES:
                    raise ValueError(f"priority must be one of {PRIORITIES}")
                task.priority = priority

            if clear_due_date:
                task.due_date = None
            elif due_date is not None:
                task.due_date = parse_due_date(due_date)

            self.store.save(tasks)
            return task

        raise TaskNotFound(f"no task with id {task_id}")


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _sort_tasks(tasks: List[Task], sort_by: str, ascending: bool) -> List[Task]:
    if sort_by == "priority":
        key = lambda t: PRIORITY_RANK[t.priority]
    elif sort_by == "due_date":
        # Tasks with no due_date sort to the end regardless of direction.
        key = lambda t: (t.due_date is None, t.due_date or "")
    else:
        key = lambda t: t.id

    return sorted(tasks, key=key, reverse=not ascending)
