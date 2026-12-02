"""Inspect historical process markers without modifying them."""
from __future__ import annotations

import json
import math

from lithiumscope.results.packaging.cache_policy import verified_file


def inspect_marker(root, row):
    import psutil

    result = {"path": row["path"], "state": "unverified", "removal_authorized": False}
    if row["hash_state"] != "verified":
        return result
    try:
        path = verified_file(root, row["path"], row["sha256"], size=int(row["size_bytes"]),
                             mtime=int(row["mtime_ns"]), single_link=True)
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        verified_file(root, row["path"], row["sha256"], size=int(row["size_bytes"]),
                      mtime=int(row["mtime_ns"]), single_link=True)
        pid = payload["pid"]
        if type(pid) is not int or pid <= 0:
            return result
        result["pid"] = pid
        recorded = payload.get("process_start")
        if isinstance(recorded, (float, int)) and not isinstance(recorded, bool) and math.isfinite(recorded) and recorded > 0:
            result["recorded_process_start"] = recorded
        else:
            recorded = None
        try:
            live = psutil.Process(pid).create_time()
        except psutil.NoSuchProcess:
            result["state"] = "pid_absent"
        except (psutil.AccessDenied, psutil.ZombieProcess):
            result["state"] = "process_identity_unavailable"
        else:
            result["state"] = ("pid_present_start_unknown" if recorded is None else
                               "matching_process_active" if abs(live - recorded) < 1 else
                               "pid_reused")
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return result
