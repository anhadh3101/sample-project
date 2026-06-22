"""Core data model for tasks."""

from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from typing import Optional

PRIORITIES = ("low", "medium", "high")
PRIORITY_RANK = {p: i for i, p in enumerate(PRIORITIES)}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_due_date(value: str) -> str:
    """Parse and normalise a due-date string to YYYY-MM-DD.

    Accepts:
      - YYYY-MM-DD
      - DD/MM/YYYY
      - today / tomorrow
    """
    value = value.strip().lower()
    today = datetime.now(timezone.utc).date()

    if value == "today":
        return today.isoformat()
    if value == "tomorrow":
        from datetime import timedelta
        return (today + timedelta(days=1)).isoformat()

    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue

    raise ValueError(
        f"unrecognised date format {value!r}. Use YYYY-MM-DD, DD/MM/YYYY, 'today', or 'tomorrow'."
    )


@dataclass
class Task:
    """A single task item."""

    id: int
    title: str
    done: bool = False
    priority: str = "medium"
    due_date: Optional[str] = None      # YYYY-MM-DD or None
    created_at: str = field(default_factory=_now_iso)

    def __post_init__(self):
        if self.priority not in PRIORITIES:
            raise ValueError(f"priority must be one of {PRIORITIES}, got {self.priority!r}")

    @property
    def is_overdue(self) -> bool:
        if self.done or self.due_date is None:
            return False
        today = datetime.now(timezone.utc).date().isoformat()
        return self.due_date < today

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            done=bool(data.get("done", False)),
            priority=str(data.get("priority", "medium")),
            due_date=data.get("due_date") or None,
            created_at=str(data.get("created_at", _now_iso())),
        )
