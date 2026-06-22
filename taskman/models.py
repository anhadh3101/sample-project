"""Core data model for tasks."""

from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from typing import List


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Task:
    """A single task item."""

    id: int
    title: str
    done: bool = False
    created_at: str = field(default_factory=_now_iso)
    depends_on: List[int] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            done=bool(data.get("done", False)),
            created_at=str(data.get("created_at", _now_iso())),
            depends_on=[int(i) for i in data.get("depends_on", [])],
        )
