"""JSON-backed persistence for tasks."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from .models import Task

DEFAULT_PATH = Path.home() / ".taskman.json"

# Fields added after the initial schema — filled in on read so old files still load.
_MIGRATION_DEFAULTS = {
    "priority": "medium",
    "due_date": None,
}


class Store:
    """Loads and saves tasks to a JSON file."""

    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        self.path = Path(path)

    def load(self) -> List[Task]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text() or "[]")
        migrated = [_migrate(item) for item in raw]
        return [Task.from_dict(item) for item in migrated]

    def save(self, tasks: List[Task]) -> None:
        data = [t.to_dict() for t in tasks]
        self.path.write_text(json.dumps(data, indent=2))

    def next_id(self, tasks: List[Task]) -> int:
        return (max((t.id for t in tasks), default=0)) + 1


def _migrate(data: dict) -> dict:
    """Back-fill missing fields so old task records remain valid."""
    result = dict(data)
    for key, default in _MIGRATION_DEFAULTS.items():
        if key not in result:
            result[key] = default
    return result
