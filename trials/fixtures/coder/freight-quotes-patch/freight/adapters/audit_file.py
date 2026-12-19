"""The audit log as a file of JSON lines, one per recorded action."""

from __future__ import annotations

import json
from pathlib import Path

from freight.application.ports import Clock


class FileAudit:
    def __init__(self, path: Path, clock: Clock) -> None:
        self._path = path
        self._clock = clock

    def record(self, action: str, **details: str) -> None:
        entry = {"at": self._clock.now().isoformat(), "action": action, **details}
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, sort_keys=True) + "\n")
