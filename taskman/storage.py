"""JSON-backed persistence for tasks."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from .models import Task

DEFAULT_PATH = Path.home() / ".taskman.json"

_MIGRATION_DEFAULTS: dict = {
    "subtasks": [],
    "depends_on": [],
}


class Store:
    """Loads and saves tasks to a JSON file."""

    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        self.path = Path(path)

    def load(self) -> List[Task]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text() or "[]")
        return [Task.from_dict(_migrate(item)) for item in raw]

    def save(self, tasks: List[Task]) -> None:
        data = [t.to_dict() for t in tasks]
        self.path.write_text(json.dumps(data, indent=2))

    def next_id(self, tasks: List[Task]) -> int:
        """Return an id one higher than the current maximum across all tasks and subtasks."""
        return _max_id(tasks) + 1


def _migrate(data: dict) -> dict:
    """Back-fill new fields so old task records remain loadable."""
    result = dict(data)
    for key, default in _MIGRATION_DEFAULTS.items():
        if key not in result:
            result[key] = default
    # Recursively migrate nested subtasks too.
    result["subtasks"] = [_migrate(s) for s in result.get("subtasks", [])]
    return result


def _max_id(tasks: List[Task]) -> int:
    best = 0
    for t in tasks:
        best = max(best, t.id, _max_id(t.subtasks))
    return best
