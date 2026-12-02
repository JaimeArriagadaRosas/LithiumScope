"""Stage portable historical derivatives, not replacements for frozen evidence."""
from __future__ import annotations

from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
from uuid import uuid4

from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.review.privacy_audit import LIMIT, inspect_text

IDENTITY_FIELDS = {"hostname", "username", "user_name", "computer_name"}


def _known_roots(root, old_roots):
    values = []
    for value in (str(root), *old_roots):
        value = str(value).replace("\\", "/").rstrip("/")
        if (not value or value == "/" or value.endswith(":")
                or not (PureWindowsPath(value).is_absolute() or PurePosixPath(value).is_absolute())):
            raise ValueError("Expected an explicit absolute workspace root, not a drive")
        values.append(value)
    return sorted(set(values), key=len, reverse=True)


def _portable_value(value, roots, workspace, changes, references):
    if not isinstance(value, str):
        return value
    raw = value.replace("\\", "/")
    for old in roots:
        windows = bool(PureWindowsPath(old).drive)
        candidate, prefix = (raw.casefold(), old.casefold()) if windows else (raw, old)
        if candidate == prefix:
            changes["workspace_root"] += 1
            return "."
        if not candidate.startswith(prefix + "/"):
            continue
        relative = raw[len(old) + 1:]
        # Embedded messages are deliberately not rewritten as paths.
        if any(c in relative for c in ("\n", "\r", "\0")):
            break
        try:
            path = safe_path(workspace, relative)
        except (OSError, ValueError):
            break
        # Limit substitution to the known project layout. Missing targets remain
        # explicit historical references for the next integrity review.
        if PurePosixPath(relative).parts[0] not in {
                "data", "results", "models", "logs", "config", "docs", "src", "scripts", "tests"}:
            break
        references[relative] = "present" if path.exists() else "missing"
        changes["workspace_relative_path"] += 1
        return relative
    return value


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _json_value(value, roots, workspace, changes, references):
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            portable_key = _portable_value(key, roots, workspace, changes, references)
            if portable_key in result:
                raise ValueError("Portable JSON keys collide")
            if key.casefold() in IDENTITY_FIELDS and isinstance(item, str) and item:
                changes["private_identity_removed"] += 1
                result[portable_key] = None
            else:
                result[portable_key] = _json_value(item, roots, workspace, changes, references)
        return result
    if isinstance(value, list):
        return [_json_value(item, roots, workspace, changes, references) for item in value]
    return _portable_value(value, roots, workspace, changes, references)


def _absolute_path(value):
    if not isinstance(value, str):
        return False
    value = value.strip().replace("\\", "/")
    return PurePosixPath(value).is_absolute() or PureWindowsPath(value).is_absolute()


def _transform(raw, suffix, roots, workspace):
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    text = raw.decode(encoding)
    changes, references = Counter(), {}
    if suffix == ".json":
        value = json.loads(text, object_pairs_hook=_unique_object)
        portable = _json_value(value, roots, workspace, changes, references)
        rendered = json.dumps(portable, ensure_ascii=False, indent=2, allow_nan=False) + "\n" if changes else text
    elif suffix == ".csv":
        rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
        if not rows or len(set(rows[0])) != len(rows[0]) or any(len(row) != len(rows[0]) for row in rows[1:]):
            raise ValueError("Ambiguous or malformed CSV structure")
        sensitive = {i for i, name in enumerate(rows[0]) if name.casefold() in IDENTITY_FIELDS}
        for row in rows[1:]:
            for i, cell in enumerate(row):
                if i in sensitive and cell:
                    row[i] = ""
                    changes["private_identity_removed"] += 1
                else:
                    row[i] = _portable_value(cell, roots, workspace, changes, references)
        if changes:
            out = io.StringIO(newline="")
            csv.writer(out, lineterminator="\r\n").writerows(rows)
            rendered = out.getvalue()
        else:
            rendered = text
    else:
        raise ValueError("Unsupported historical format")
    hits = inspect_text(rendered)
    # Inspect decoded JSON scalars too, avoiding missed escaped credentials or paths.
    if suffix == ".json":
        def inspect_values(item):
            if isinstance(item, dict):
                for k, v in item.items():
                    yield from inspect_values(k)
                    yield from inspect_values(v)
            elif isinstance(item, list):
                for v in item:
                    yield from inspect_values(v)
            elif isinstance(item, str):
                yield from inspect_text(item)
        hits += list(inspect_values(portable))
        def scalars(item):
            if isinstance(item, dict):
                for key, child in item.items():
                    yield key
                    yield from scalars(child)
            elif isinstance(item, list):
                for child in item:
                    yield from scalars(child)
            elif isinstance(item, str):
                yield item
        if any(_absolute_path(value) for value in scalars(portable)):
            hits.append({"kind": "unrecognized_absolute_path"})
    elif any(_absolute_path(cell) for row in rows for cell in row):
        hits.append({"kind": "unrecognized_absolute_path"})
    return (rendered.encode("utf-8") if changes else raw), dict(changes), references, sorted({h["kind"] for h in hits})


def verify_derivative(original, staged, suffix, workspace, record):
    """Reproduce only authorized path/identity transformations from original bytes.

    Infer historical roots from observed path substitutions rather than persisting
    private roots. This checks scientific value preservation, not report authenticity.
    """
    def decode(raw):
        encoding = "utf-16" if raw.startswith((b"\\xff\\xfe", b"\\xfe\\xff")) else "utf-8-sig"
        return raw.decode(encoding)

    def parse(raw):
        text = decode(raw)
        if suffix == ".json":
            return json.loads(text, object_pairs_hook=_unique_object)
        if suffix == ".csv":
            return list(csv.reader(io.StringIO(text, newline=""), strict=True))
        raise ValueError("Unsupported historical format")

    roots = set()

    def infer(before, after):
        if isinstance(before, dict) and isinstance(after, dict):
            for (old_key, old_value), (new_key, new_value) in zip(
                    before.items(), after.items(), strict=True):
                infer(old_key, new_key)
                infer(old_value, new_value)
        elif isinstance(before, list) and isinstance(after, list):
            for old_value, new_value in zip(before, after, strict=True):
                infer(old_value, new_value)
        elif isinstance(before, str) and isinstance(after, str) and before != after:
            if not _absolute_path(before):
                return
            normalized = before.replace("\\", "/")
            if after == ".":
                roots.add(normalized)
            elif after and normalized.endswith("/" + after):
                roots.add(normalized[:-(len(after) + 1)])

    infer(parse(original), parse(staged))
    rebuilt, changes, references, findings = _transform(
        original, suffix, _known_roots(workspace, roots), workspace)
    if (rebuilt != staged or changes != record["changes"] or findings
            or set(references) != set(record["references"])
            or any(state not in {"present", "missing"} for state in record["references"].values())
            or record["state"] != ("portable_derivative" if changes else "unchanged_verified")):
        raise ValueError("Historical derivative differs from permitted transformations")


def prepare_history(root, rows, *, map_digest, old_roots=(), apply=False, progress=None):
    root = Path(root).resolve(strict=True)
    if not rows:
        raise ValueError("Empty historical selection")
    roots = _known_roots(root, old_roots)
    records, payloads = [], []
    seen = set()
    for i, row in enumerate(rows, 1):
        relative, expected = row["path"], row["sha256"]
        if (not relative.startswith("results/") or relative.startswith("results/packaging/")
                or relative.casefold() in seen):
            raise ValueError("Unexpected or duplicate historical source")
        seen.add(relative.casefold())
        item = {"source": relative, "original_sha256": expected, "portable_sha256": None,
                "state": "blocked", "changes": {}, "references": {}, "findings": []}
        records.append(item)
        try:
            path = verified_file(root, relative, expected)
            if path.stat().st_size > LIMIT:
                raise ValueError("Historical text exceeds inspection limit")
            raw = path.read_bytes()
            if sha256(raw).hexdigest() != expected:
                raise ValueError("Historical input changed")
            data, changes, references, findings = _transform(raw, path.suffix.lower(), roots, root)
            verified_file(root, relative, expected)
            item.update(changes=changes, references=references, findings=findings)
            if findings:
                item["state"] = "manual_privacy_review"
            else:
                item.update(state="portable_derivative" if changes else "unchanged_verified",
                            portable_sha256=sha256(data).hexdigest())
                payloads.append((relative, data, item["portable_sha256"]))
        except (OSError, ValueError, UnicodeError, TypeError) as exc:
            item["reason"] = type(exc).__name__
        if progress:
            progress(i, len(rows))
    complete = len(payloads) == len(records)
    report = {"schema_version": 1, "scope": "historical_portability_staging",
              "recovery_map_sha256": map_digest, "source_count": len(records),
              "counts": dict(Counter(r["state"] for r in records)),
              "files": records, "all_selected_text_screened": complete,
              "internal_hash_contracts_reconciled": False, "restoration_verified": False,
              "package_authorized": False, "publication_authorized": False,
              "originals_modified": False, "fits": 0}
    if not apply:
        return None, report
    base = safe_path(root, "results/packaging/migrations/history_portable_" + uuid4().hex)
    base.mkdir(parents=True, exist_ok=False)
    # A partial stage is useful for review, but never eligible for packaging.
    for relative, raw, digest in payloads:
        target = safe_path(root, base.relative_to(root).as_posix() + "/copies/" + relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        verified_file(root, target.relative_to(root).as_posix(), digest)
    for row in rows:
        verified_file(root, row["path"], row["sha256"])
    write_json(base / "portability_report.json", report)
    return base, report
