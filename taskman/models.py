"""Core data model for tasks."""

from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from typing import List, Optional


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Task:
    """A single task item.

    subtasks  — nested child tasks (stored inline, displayed indented).
    depends_on — IDs of tasks that must finish before this one can start.
    """

    id: int
    title: str
    done: bool = False
    created_at: str = field(default_factory=_now_iso)
    subtasks: List["Task"] = field(default_factory=list)
    depends_on: List[int] = field(default_factory=list)

    def to_dict(self) -> dict:
        # asdict recurses into nested dataclasses automatically.
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            done=bool(data.get("done", False)),
            created_at=str(data.get("created_at", _now_iso())),
            subtasks=[cls.from_dict(s) for s in data.get("subtasks", [])],
            depends_on=[int(i) for i in data.get("depends_on", [])],
        )

    @property
    def is_blocked(self) -> bool:
        """True when the task has at least one unresolved dependency id recorded."""
        return bool(self.depends_on)
