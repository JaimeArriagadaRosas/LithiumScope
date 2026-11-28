"""Rebuildable session index, never a source of authority for deleting evidence."""
from __future__ import annotations

import json
from pathlib import Path
import os

from lithiumscope.results.atomic_exports import write_json


def rebuild_index(root: Path) -> bool:
    """Serialize writers; a busy/stale lock leaves the previous index intact."""
    root = Path(root)
    lock = root / ".index.lock"
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return False
    try:
        os.close(descriptor)
        sessions = []
        for directory in sorted((root / "sessions").iterdir()):
            if directory.is_symlink() or not directory.is_dir():
                continue
            path = directory / "session.json"
            record = {"session_id": directory.name, "path": directory.relative_to(root).as_posix(),
                      "state": "historical_unclassified"}
            try:
                if not path.is_symlink():
                    manifest = json.loads(path.read_text(encoding="utf-8"))
                    if manifest.get("session_id") == directory.name:
                        record.update({key: manifest.get(key) for key in
                                       ("state", "started_at_utc", "ended_at_utc", "errors")})
            except (OSError, ValueError, AttributeError):
                pass
            sessions.append(record)
        write_json(root / "index.json", {"schema_version": 1, "paths_relative_to": "logs",
                                         "rebuildable": True, "sessions": sessions})
        return True
    finally:
        lock.unlink(missing_ok=True)
