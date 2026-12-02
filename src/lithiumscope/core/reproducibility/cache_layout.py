"""Stable single-level buckets for immutable satellite cache entries."""
from hashlib import sha256
from pathlib import Path
import re


def cache_relative(filename, *, digits=1):
    if (not isinstance(filename, str) or not filename or Path(filename).name != filename
            or filename in {".", ".."} or any(c in filename for c in ("/", chr(92), ":"))
            or digits not in {1, 2}):
        raise ValueError("Invalid cache identity")
    stem = Path(filename).stem
    token = stem if re.fullmatch(r"[0-9a-f]{22,64}", stem) else sha256(stem.encode()).hexdigest()
    return Path(token[:digits]) / filename


def cache_entry(directory, filename, *, digits=1):
    directory = Path(directory)
    old = directory / filename
    new = directory / cache_relative(filename, digits=digits)
    if old.exists() and new.exists():
        raise ValueError("Ambiguous satellite cache entry")
    path = old if old.exists() else new
    for part in (directory, path.parent, path):
        if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("Linked satellite cache entry")
    return path
