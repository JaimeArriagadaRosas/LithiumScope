"""Build and independently restore the deduplicated scientific evidence archive."""
from __future__ import annotations

from hashlib import sha256
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from openpyxl import Workbook
from lithiumscope.results.excel_exporter import _style_sheet
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_policy import safe_path
from .evidence import TEXT
from .catalog_verification import verify_catalogs
from .preparation_views import preparation_views

ARCHIVE = "scientific-evidence.zip"


def digest(data):
    return sha256(data).hexdigest()


def portable(raw, suffix, root):
    """Retain original identities separately; remove local workspace roots."""
    if suffix not in TEXT:
        return raw
    text = raw.decode("utf-8-sig")
    variants = {str(root), root.as_posix(), str(root).replace("\\", "\\\\")}
    for value in sorted(variants, key=len, reverse=True):
        text = re.sub(re.escape(value) + r"[/\\]+", "", text, flags=re.IGNORECASE)
    # Frozen manifests may identify another clone or external runtime paths.
    pattern = r"""(?i)[A-Z]:[/\\]+[^"'<>|\r\n,;]*?[/\\]+(?=(?:data|results|models|logs|config|docs|src|scripts)[/\\])"""
    text = re.sub(pattern, "", text)
    if suffix in {".json", ".jsonl"}:
        def clean(value):
            if isinstance(value, list):
                return [clean(v) for v in value]
            if isinstance(value, dict):
                return {k: (None if k.lower() in {"hostname", "machine_name"} else clean(v))
                        for k, v in value.items()}
            if isinstance(value, str):
                return value.replace("\\", "/") if re.match(r"^(data|results|models|logs|config|docs|src|scripts)[/\\]", value) else value
            return value
        if suffix == ".json":
            text = json.dumps(clean(json.loads(text)), ensure_ascii=False, indent=2) + "\n"
        else:
            text = "\n".join(json.dumps(clean(json.loads(line)), ensure_ascii=False)
                             for line in text.splitlines() if line.strip()) + "\n"
    # Do not silently publish other absolute local paths in text payloads.
    text = re.sub(r"(?i)[A-Z]:[/\\]+[^\"'\r\n,;<>|]+", "<external-path>", text)
    return text.encode("utf-8")


def collect(root, sources, archive, required):
    entries, stored = [], {}
    removed, generated = preparation_views(root, sources, required)

    def store(relative, member, raw, data):
        original, identity = digest(raw), digest(data)
        destination = stored.get(identity)
        if destination is None:
            if member in stored.values():
                raise ValueError(f"Archive path collision: {member}")
            archive.writestr(member, data)
            stored[identity] = destination = member
        entries.append({"source_path": relative, "logical_path": member, "stored_path": destination,
                        "original_sha256": original, "portable_sha256": identity,
                        "original_bytes": len(raw), "portable_bytes": len(data),
                        "modified": original != identity})

    for relative, member in sorted(sources.items()):
        if relative in removed:
            continue
        path = safe_path(root, relative)
        before = path.stat()
        raw = path.read_bytes()
        original = digest(raw)
        after = path.stat()
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise ValueError(f"Changed evidence: {relative}")
        if relative in required and original != required[relative]:
            raise ValueError(f"Frozen input changed: {relative}")
        data = portable(raw, path.suffix.lower(), root)
        store(relative, member, raw, data)
    for relative, member, data in generated:
        store(relative, member, data, data)
    return entries


def model_index(models):
    result = {}
    for key, value in models.items():
        final = value["final"]
        metadata = value["metadata"]
        result[key] = {
            "run_id": final["run_id"], "winner": final["summary"]["winner"],
            "model_sha256": metadata["model_sha256"], "metrics": metadata.get("metrics"),
            "release_gate": metadata.get("release_gate"),
            "runs": [{"run_id": item["run_id"], "commit": item.get("runtime", {}).get("git_commit"),
                      "state": item["state"]} for item in value["runs"].values()],
        }
    return result


def readme(models, notes):
    rows = "\n".join(f"| {key} | {item['winner']} | {item['run_id']} |"
                     for key, item in models.items())
    lineage = "\n".join(f"- **{key}:** " + " -> ".join(r["run_id"] for r in item["runs"])
                        for key, item in models.items())
    limitations = "\n".join("- " + note for note in notes)
    return f"""# LithiumScope | Scientific Evidence

> Selected release-model development and reconstruction records.

## 1. Overview

This compact archive preserves the scientific process leading to the selected models.
It complements the versioned source and separate development history. Excluded: fitted weights,
raw or processed training datasets, feature matrices, satellite pixels, source code and software test audits.

## 2. Selected models

| Model | Selected variant | Run ID |
| --- | --- | --- |
{rows}

Selection for evidence packaging does not imply promotion, activation or external validation.

## 3. Archive structure

```text
scientific-evidence/
|-- model_1/ and model_2/
|   |-- 01_data/
|   |-- 02_eda/
|   |-- 03_training/
|   |-- 04_fine_tuning/
|   `-- 05_validation/
|-- integration/
|-- docs/
|   `-- SELECTION.md
|-- README.md
|-- manifest.json
|-- history_index.xlsx
|-- workspace_map.json
|-- hash_reconciliation.json
`-- verification.json
```

Only existing, applicable evidence is included. Shared identical payloads are stored once;
consult the inventory for their other logical locations.

## 4. Scientific development

{lineage}

Follow the run records, effective configuration, dataset identity, partitions,
optimization studies and comparisons. Model 1 uses a restricted academic domain.
Model 2 compares original, refined and fusion candidates on recorded development folds.

## 5. Model reconstruction

1. Identify each run and check out its recorded Git commit in an isolated workspace.
   Use run.json for the recorded Python, dependency and resource versions.
2. Recover the input sources and reproduce acquisition, cleaning and feature preparation
   from 01_data, 02_eda and the recorded configuration snapshots. Match dataset hashes,
   feature schemas and row/fold identities before fitting.
3. Reproduce the EDA and training competition, then the documented refinement
   stages using the recorded search studies and selected parameters.
4. Compare reconstructed predictions and metrics with the archived OOF and fold evidence.
5. Consult development-history.zip for earlier release evidence when needed.

Acquire the datasets independently; this archive records how to reconstruct them. A new execution is not assumed to be
identical merely because the archived files have been restored.

## 6. Evaluation and comparison

Keep development, spatial and external evaluation scopes distinct. Read the
[selection record](docs/SELECTION.md) and model metadata rather than interpreting scores alone.
No release gate is changed by this archive.

## 7. Inventory and traceability

| File | Role |
| --- | --- |
| manifest.json | Source identities, commits, selected models and included files |
| history_index.xlsx | Searchable inventory and run lineage |
| workspace_map.json | Portable restoration paths and hashes |
| hash_reconciliation.json | Original and portable identities for transformed records |
| verification.json | Independently verified archive contents and restoration |

Original SHA-256 values remain the historical contracts. Portable copies may have
normalized paths or machine identifiers; their hashes are recorded separately.
A portable derivative does not satisfy an original byte-level hash contract without
explicit reconciliation. Use the recorded original hashes to identify original inputs.

## 8. Archive restoration

Extract into an isolated directory. For every workspace_map.json files entry,
copy the stored_path member to the source_path location relative to an isolated
workspace root. Verify sha256 after copying. Do not overwrite active files.
Restoration reproduces portable evidence, not fitted models or omitted data.
If an EDA folder includes table_catalog.json, its descriptive CSV tables are stored
in the indexed workbook sheets. The catalog records the original encoding, line
ending, dimensions and SHA-256 for exact reconstruction; do not infer values from
the displayed precision. Technical CSV files remain separate.
Candidate diagnostic tables with identical schemas are combined by family
and variant in candidate_diagnostics.xlsx. Its companion JSON catalog records
the original row spans, encoding and hashes for exact CSV reconstruction.

## 9. Known limitations

{limitations}
- No retraining or model promotion is performed by packaging.
""".replace("`", "`")


def workbook(path, entries, models):
    book = Workbook()
    sheet = book.active
    sheet.title = "files"
    keys = list(entries[0]) if entries else []
    sheet.append(keys)
    for row in entries:
        sheet.append([row[k] for k in keys])
    sheet = book.create_sheet("runs")
    sheet.append(["model", "run_id", "commit", "state", "selected"])
    for model, value in models.items():
        for run in value["runs"]:
            sheet.append([model, run["run_id"], run["commit"], run["state"],
                          value["run_id"] == run["run_id"]])
    for sheet in book:
        _style_sheet(sheet)
    book.save(path)
    book.close()


def restore_check(path, entries):
    expected = {r["stored_path"]: r["portable_sha256"] for r in entries}
    with ZipFile(path) as archive, TemporaryDirectory() as temp:
        if len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError("Duplicate ZIP names")
        if archive.testzip() is not None:
            raise ValueError("ZIP integrity failure")
        root = Path(temp).resolve()
        for member, identity in expected.items():
            if digest(archive.read(member)) != identity:
                raise ValueError("Archive payload hash mismatch")
        for row in entries:
            path = safe_path(root, row["source_path"])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(archive.read(row["stored_path"]))
            if file_sha256(path) != row["portable_sha256"]:
                raise ValueError("Restored evidence hash mismatch")
        catalogs = verify_catalogs(root, entries)
    return {"state": "complete", "payloads_verified": len(expected),
            "workspace_paths_verified": len(entries), **catalogs,
            "retraining_performed": False}


def build(root, directory, inv, models, required, commit):
    path = directory / ARCHIVE
    models = model_index(models)
    with ZipFile(path, "x", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        entries = collect(root, inv.sources, archive, required)
        manifest = {"schema_version": 1, "scope": "selected_release_evidence",
                    "packaging_commit": commit, "models": models, "entries": entries,
                    "notes": inv.notes, "models_included": 0,
                    "frozen_reference_hashes_verified": len(required)}
        mapping = {"files": [{**{k: r[k] for k in ("source_path", "logical_path", "stored_path", "original_sha256")},
                              "sha256": r["portable_sha256"]} for r in entries]}
        reconciliation = {"modified_files": [r for r in entries if r["modified"]]}
        for name, value in (("manifest.json", manifest), ("workspace_map.json", mapping),
                            ("hash_reconciliation.json", reconciliation)):
            archive.writestr(name, json.dumps(value, ensure_ascii=False, indent=2))
        archive.writestr("README.md", readme(models, inv.notes))
        archive.writestr("integration/README.md", "# Integrated evaluation\n\n" + next(note for note in inv.notes if "demonstration" in note.lower()) + "\n")
        decision = ["# Selected scientific decisions", "",
                    "The selected candidates are recorded below without changing their release gates.", ""]
        for model, item in models.items():
            decision.extend([f"## {model}", "", f"- Selected variant: {item['winner']}",
                             f"- Run: {item['run_id']}", f"- Release gate: {item['release_gate']}", ""])
        archive.writestr("docs/SELECTION.md", "\n".join(decision))
        workbook(directory / "history_index.xlsx", entries, models)
        archive.write(directory / "history_index.xlsx", "history_index.xlsx")
    verified = restore_check(path, entries)
    with ZipFile(path, "a", compression=ZIP_DEFLATED) as archive:
        archive.writestr("verification.json", json.dumps(verified, indent=2))
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("Final ZIP integrity failure")
    write_json(directory / "manifest.json", manifest)
    write_json(directory / "verification.json", {**verified, "archive_sha256": file_sha256(path),
                                                  "archive_bytes": path.stat().st_size})
    (directory / "history_index.xlsx").unlink()
    return verified
