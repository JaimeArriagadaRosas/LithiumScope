"""Temporary repair of current operational reports, never of historical originals."""
from __future__ import annotations

from collections import defaultdict
import csv
from datetime import datetime
import json
from pathlib import Path, PurePosixPath
import shutil
from uuid import uuid4
from xml.etree import ElementTree

import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.excel_exporter import _csv_frame, export_workbook
from lithiumscope.results.packaging.review.audit import _load_audit
from lithiumscope.results.packaging.cache_policy import assert_idle, safe_path, verified_file
from lithiumscope.results.packaging.review.inventory import git_tracked, reparse

CURRENT = "results/packaging/current"
PREFIXES = ("fold_metrics", "oof_predictions", "high_lithium_confusion",
            "high_lithium_residuals", "robustness")
SUCCESS = {"complete", "completed", "passed", "success"}
TERMINAL = SUCCESS | {"failed", "partial", "incomplete"}


def _verified(root, row):
    if row["hash_state"] != "verified":
        raise ValueError("Unverified source: " + row["path"])
    return verified_file(root, row["path"], row["sha256"],
                         size=int(row["size_bytes"]), mtime=int(row["mtime_ns"]))


def _scope(path):
    parts = PurePosixPath(path).parts
    if len(parts) == 5 and parts[0] == "results" and parts[1] in {"model_1", "model_2"}:
        model, area, run, name = parts[1:]
        if area == "runs" and name == "run.json" and run.startswith("training_"):
            return model, "training", run
        if area == "eda" and name == "manifest.json" and run.startswith("eda_"):
            return model, "eda", run
        if area == "predictions" and name == "manifest.json" and run.startswith(("complete_", "demonstration_")):
            return model, run.split("_", 1)[0], run
    if (len(parts) == 6 and parts[:2] == ("results", "tests")
            and parts[2] in {"validation", "focused"} and parts[3] == "runs"
            and parts[-1] == "summary.json"):
        return "tests", parts[2], parts[4]
    return None


def select_runs(root, rows, protected_run=None):
    groups = defaultdict(list)
    for row in rows:
        scope = _scope(row["path"])
        if not scope or row["hash_state"] != "verified":
            continue
        try:
            record = json.loads(_verified(root, row).read_text(encoding="utf-8-sig"))
            if record.get("state") not in TERMINAL or record.get("run_id") != scope[2] or record.get("active_process"):
                continue
            model, area, run = scope
            good = record["state"] in SUCCESS
            if area in {"eda", "complete", "demonstration"} and not good:
                continue
            if area == "training" and record.get("summary", {}).get("refinement_source"):
                area = "fine_tuning"
            if model == "tests":
                from lithiumscope.results.validation_storage import profile, pytest_passed
                from hashlib import sha256
                good = pytest_passed(record) and record.get("exit_code") == 0
                area = area + "/" + sha256(profile(record).encode()).hexdigest()[:10]
            stamp = record.get("completed_at_utc") or record.get("created_at_utc")
            order = datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp() if stamp else int(row["mtime_ns"]) / 1e9
            groups[model, area].append((order, row["path"], good, record))
        except (OSError, ValueError, TypeError, AttributeError):
            continue
    selected = {}
    for (model, area), items in sorted(groups.items()):
        items.sort(key=lambda item: item[:2], reverse=True)
        picks = [("latest", items[0])]
        valid = next((item for item in items if item[2]), None)
        if valid and valid != items[0]:
            picks.append(("latest_success", valid))
        if model == "model_1" and area == "training" and protected_run:
            pinned = next((item for item in items if item[3]["run_id"] == protected_run), None)
            if pinned and all(item != pinned for _, item in picks):
                picks.append(("refinement_source", pinned))
        for role, (_, path, good, record) in picks:
            selected[f"{model}/{area}/{role}"] = {
                "source": str(PurePosixPath(path).parent), "record": path,
                "run_id": record["run_id"], "state": record["state"], "successful": good}
    return selected


def _json_rows(value, prefix=()):
    if isinstance(value, dict) and value:
        for key, child in value.items():
            yield from _json_rows(child, (*prefix, str(key)))
    elif isinstance(value, list) and value:
        for index, child in enumerate(value):
            yield from _json_rows(child, (*prefix, str(index)))
    else:
        yield {"field": "/".join(prefix), "value": value if isinstance(value, (str, int, float, bool))
               else json.dumps(value, ensure_ascii=False)}


def _append(sheets, name, frame, variant):
    if variant:
        if "variant_id" in frame and not frame.variant_id.eq(variant).all():
            raise ValueError("Inconsistent variant identity")
        if "variant_id" not in frame:
            frame.insert(0, "variant_id", variant)
    if name in sheets:
        old = sheets[name]
        if "variant_id" not in old or "variant_id" not in frame:
            raise ValueError("Ambiguous duplicate table " + name)
        overlap = set(old.variant_id) & set(frame.variant_id)
        for identity in overlap:
            first = old.loc[old.variant_id.eq(identity)].reset_index(drop=True)
            second = frame.loc[frame.variant_id.eq(identity)].reset_index(drop=True)
            if set(first.columns) != set(second.columns) or not first.equals(second[first.columns]):
                raise ValueError("Conflicting duplicate variant " + str(identity))
        frame = pd.concat([old, frame.loc[~frame.variant_id.isin(overlap)]], ignore_index=True, sort=False)
    sheets[name] = frame


def _table(relative, file, sheets):
    name = relative.stem
    if file.suffix == ".json":
        value = json.loads(file.read_text(encoding="utf-8-sig"))
        if name.startswith("preprocessing_"):
            value = {name.removeprefix("preprocessing_"): value}
        frame = pd.DataFrame(list(_json_rows(value)))
        sheets["preprocessing"] = pd.concat([sheets.get("preprocessing", pd.DataFrame()), frame], ignore_index=True).drop_duplicates()
        return "preprocessing", len(frame)
    frame = _csv_frame(file)
    if name == "numeric_correlations":
        frame = frame.rename(columns={"row_label": "variable"})
    variant = None
    for prefix in PREFIXES:
        if name.startswith(prefix + "_"):
            name, variant = prefix, name[len(prefix)+1:]
            break
    if relative.parts[0] == "scientific_diagnostics":
        name = "diag_" + name
    _append(sheets, name, frame, variant)
    return name, len(frame)


def _is_table(relative):
    if relative.parts[0] in {"tables", "scientific_diagnostics"}:
        return relative.suffix == ".csv" or (relative.stem.startswith("preprocessing") and relative.suffix == ".json")
    return relative.as_posix() in {"joint/training_vs_external.csv", "joint/cross_model/joined_cases.csv",
                                   "joint/cross_model/correlations.csv", "joint/cross_model/concordance.csv"}


def _test_tables(file, sheets):
    if file.name == "junit.xml":
        cases = []
        for case in ElementTree.parse(file).iter("testcase"):
            outcome = next((tag for tag in ("failure", "error", "skipped") if case.find(tag) is not None), "passed")
            cases.append({"module": case.get("classname"), "test": case.get("name"),
                          "seconds": float(case.get("time", 0)), "outcome": outcome})
        sheets["pruebas"] = pd.DataFrame(cases)
    else:
        payload = json.loads(file.read_text(encoding="utf-8-sig"))
        if file.name == "summary.json":
            sheets["resumen"] = pd.DataFrame([{"state": payload.get("state"), **payload.get("counts", {}),
                                               "git_commit": payload.get("git_commit")}])
            sheets["incidencias"] = pd.DataFrame(payload.get("details", {}).get("nonpassing", []))
        else:
            sheets["criterios"] = pd.DataFrame([{"criterion": k, "state": v.get("state")}
                                                for k, v in payload.get("criteria", {}).items()])


def repair_tables(root, selection, rows, destination):
    source = selection["source"]
    sheets, inputs, origins, omissions = {}, {}, [], []
    for row in rows:
        if not row["path"].startswith(source + "/"):
            continue
        relative = PurePosixPath(row["path"]).relative_to(source)
        test = source.startswith("results/tests/") and relative.as_posix() in {"summary.json", "criterion_evidence.json", "junit.xml"}
        if not (test or _is_table(relative) or row["path"] == selection["record"]):
            continue
        try:
            file = _verified(root, row)
            if test:
                _test_tables(file, sheets)
            elif _is_table(relative):
                sheet, count = _table(relative, file, sheets)
                origins.append({"sheet": sheet, "path": row["path"], "sha256": row["sha256"], "rows": count})
            _verified(root, row)
            inputs[row["path"]] = row["sha256"]
        except (OSError, ValueError, TypeError, KeyError, csv.Error, ElementTree.ParseError) as exc:
            omissions.append({"path": row["path"], "reason": str(exc)})
    if not sheets:
        return {"state": "no_tables", "inputs": inputs, "omissions": omissions}
    sheets["Fuentes"] = pd.DataFrame(origins, columns=["sheet", "path", "sha256", "rows"])
    if omissions:
        sheets["Omisiones"] = pd.DataFrame(omissions)
    output = export_workbook(destination, sheets, include_index=True)
    for name, digest in inputs.items():
        verified_file(root, name, digest)
    return {"state": "partial" if omissions else "complete", "inputs": inputs,
            "output_sha256": file_sha256(output), "omissions": omissions, "sheets": len(sheets)}


def _check_view(directory):
    if reparse(directory):
        raise ValueError("Unsafe operational view")
    path = directory / "manifest.json"
    if reparse(path):
        raise ValueError("Unsafe operational manifest")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("scope") != "temporary_operational_views":
        raise ValueError("Unrecognized operational view")
    expected = {"manifest.json": file_sha256(path)}
    for key, report in manifest["reports"].items():
        if report.get("output_sha256"):
            expected[key + ".xlsx"] = report["output_sha256"]
    actual = {}
    for file in directory.rglob("*"):
        if reparse(file):
            raise ValueError("Linked operational view")
        if file.is_file():
            actual[file.relative_to(directory).as_posix()] = file_sha256(file)
    if actual != expected:
        raise ValueError("Operational view differs from its manifest")
    return manifest


def refresh_operational_views(audit, root=PROJECT_ROOT, *, preview_only=False, progress=None):
    root = Path(root).resolve(strict=True)
    rows, _, audit_hash = _load_audit(root, audit)
    from lithiumscope.core.configuration.loading import read_group
    protected = None
    try:
        protected = read_group("model_1_fine_tuning", root / "config")["candidate"]["source_run"]
    except (OSError, ValueError, KeyError):
        pass
    selected = select_runs(root, rows, protected)
    if preview_only:
        return {"state": "preview", "selected": selected}
    assert_idle(root)
    tracked, known = git_tracked(root)
    if not known or any(path.casefold().startswith(CURRENT.casefold() + "/") for path in tracked):
        raise ValueError("Operational view destination is tracked or unverified")
    destination = safe_path(root, CURRENT)
    stage = safe_path(root, "results/packaging/migrations/operational_" + uuid4().hex)
    stage.mkdir(parents=True, exist_ok=False)
    reports = {}
    try:
        for i, (key, item) in enumerate(selected.items(), 1):
            assert_idle(root)
            reports[key] = repair_tables(root, item, rows, stage / (key + ".xlsx"))
            if progress:
                progress("repair", i, len(selected), "Consolidación de resultados operativos")
        manifest = {"schema_version": 1, "scope": "temporary_operational_views", "audit_sha256": audit_hash,
                    "selected": selected, "reports": reports, "fits": 0, "originals_modified": False}
        write_json(stage / "manifest.json", manifest)
        _check_view(stage)
        backup = stage.with_name(stage.name + "_previous")
        if destination.exists():
            _check_view(destination)
            destination.rename(backup)
        try:
            assert_idle(root)
            stage.rename(destination)
            _check_view(destination)
        except BaseException:
            if destination.exists() and not stage.exists():
                destination.rename(stage)
            if backup.exists() and not destination.exists():
                backup.rename(destination)
            raise
        if backup.exists():
            shutil.rmtree(backup)
        return {"state": "partial" if any(v["state"] != "complete" for v in reports.values()) else "complete",
                "selected": selected, "reports": reports, "directory": destination}
    finally:
        if stage.exists():
            shutil.rmtree(stage)
