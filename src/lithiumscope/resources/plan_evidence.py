"""Resource plan evidence keyed by candidate; historical bytes remain recoverable."""
from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
from threading import RLock
from uuid import uuid4

_lock = RLock()


def _raw(value, line_ending="\r\n"):
    return json.dumps(value, indent=2).replace("\n", line_ending).encode("utf-8")


def _read(path):
    return json.loads(path.read_bytes()) if path.exists() else {"schema_version": 1, "plans": {}, "originals": {}}


def _publish(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        temp.write_bytes(json.dumps(value, indent=2, ensure_ascii=False).encode("utf-8"))
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def record_plan(path, payload, *, key=None):
    path = Path(path)
    with _lock:
        if key is None:
            _publish(path, payload)
            return
        record = _read(path)
        if record["schema_version"] != 1:
            raise ValueError("Unsupported resource plan catalog")
        # Repeated executions replace only the current candidate, never its peers.
        record["plans"][key] = payload
        record["originals"].pop(key, None)
        _publish(path, record)


def restore_original(catalog, key):
    original = catalog["originals"][key]
    raw = _raw(catalog["plans"][key], original["line_ending"])
    if sha256(raw).hexdigest() != original["sha256"]:
        raise ValueError("Resource plan source digest differs")
    return raw


def migrate_plans(directory):
    """Consolidate byte-reversible legacy plans; leave incompatible files untouched."""
    directory = Path(directory)
    target = directory / "resource_plans.json"
    if target.exists():
        raise ValueError("Existing resource plan catalog; manual reconciliation required")
    record = _read(target)
    sources = {}
    for path in sorted(directory.glob("resource_plan_*.json")):
        raw = path.read_bytes()
        key = path.stem.removeprefix("resource_plan_")
        value = json.loads(raw)
        ending = "\r\n" if b"\r\n" in raw else "\n"
        if _raw(value, ending) != raw:
            continue
        record["plans"][key] = value
        record["originals"][key] = {"file": path.name, "sha256": sha256(raw).hexdigest(),
                                    "line_ending": ending}
        sources[key] = path
    if not sources:
        return 0
    _publish(target, record)
    saved = _read(target)
    try:
        for key, source in sources.items():
            if source.read_bytes() != restore_original(saved, key):
                raise ValueError("Resource plan changed during migration")
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    retired = []
    try:
        for key, source in sources.items():
            source.unlink()
            retired.append(key)
    except BaseException:
        for key in retired:
            sources[key].write_bytes(restore_original(saved, key))
        target.unlink(missing_ok=True)
        raise
    return len(sources)
