"""Model-owned prediction artifacts and verified transient report assembly."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from uuid import uuid4

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json, write_table, write_legacy_evidence_json
from lithiumscope.results.organization.layout import model_result_root
from lithiumscope.results.organization.figure_paths import figure_relative
from lithiumscope.results.prediction_artifacts import session_artifact, verify_report_sources

GROUPS = ("model_1", "model_2")


def run_directory(results, group, run_id):
    if not run_id or Path(run_id).name != run_id or any(x in run_id for x in ("/", chr(92), ":", "..")):
        raise ValueError("Invalid prediction run ID")
    return model_result_root(results, group, "predictions") / run_id


def new_run_id(mode):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{mode}_{stamp}_{uuid4().hex[:12]}"


def _owner(relative):
    parts = Path(relative).parts
    name = parts[-1]
    if parts[0] in GROUPS:
        return parts[0], ("tables/" + name if name == "predictions.csv" else "/".join(parts[1:]))
    if parts[0] == "inputs":
        return ("model_2" if name.startswith("model_2") else "model_1"), relative
    if parts[0] == "cross_model" and len(parts) > 2 and parts[1] == "figures":
        if name.startswith(("eda_model_2_", "model_2_", "li_real_vs_model_2", "sentinel_")):
            return "model_2", figure_relative("figures/" + "/".join(parts[2:]))
        if name.startswith(("eda_model_1_", "model_1_absolute_", "model_1_ood_", "li_real_vs_model_1", "research_")):
            return "model_1", figure_relative("figures/" + "/".join(parts[2:]))
    return "model_1", "joint/" + relative


def publish_integrated(source, results, *, historical=False):
    source, results = Path(source), Path(results)
    run_id = source.name
    manifest_path = source / "prediction_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    if not historical:
        if manifest.get("state") != "complete" or manifest.get("run_id") != run_id:
            raise ValueError("Prediction not complete")
        verify_report_sources(source, manifest)
    paths = {g: run_directory(results, g, run_id) for g in GROUPS}
    if any(p.exists() for p in paths.values()):
        raise FileExistsError(run_id)
    records = {g: {} for g in GROUPS}
    results.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".prediction-publish-", dir=results) as temporary:
        stage = Path(temporary)
        for p in sorted(source.rglob("*")):
            if p.is_symlink():
                raise ValueError("Unexpected linked prediction artifact")
            if not p.is_file():
                continue
            relative = p.relative_to(source).as_posix()
            group, target = _owner(relative)
            dest = session_artifact(stage / group, target)
            if dest.exists():
                raise ValueError("Prediction artifact collision")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)
            digest = file_sha256(p)
            if file_sha256(dest) != digest:
                raise ValueError("Prediction copy hash mismatch")
            records[group][relative] = {"path": target, "sha256": digest}
        completed = []
        try:
            for g in GROUPS:
                state = "complete" if manifest and (historical or manifest.get("state") == "complete") else "partial"
                write_legacy_evidence_json(stage / g / "manifest.json", {
                    "schema_version": 3, "run_id": run_id,
                    "model_group": g, "mode": manifest.get("mode", run_id.split("_")[0]),
                    "state": state, "integrated": True,
                    "created_at_utc": manifest.get("created_at_utc"),
                    "model": manifest.get("models", {}).get(g),
                    "metrics": manifest.get("metrics", {}).get(g + "_external"),
                    "peer_model": GROUPS[1] if g == GROUPS[0] else GROUPS[0],
                    "shared_owner": "model_1", "files": records[g],
                })
                paths[g].parent.mkdir(parents=True, exist_ok=True)
                (stage / g).rename(paths[g])
                completed.append(paths[g])
        except Exception:
            for p in reversed(completed):
                shutil.rmtree(p)
            raise
    return paths


def resolve_prediction(raw, results):
    candidate = Path(raw)
    if candidate.is_dir():
        return candidate.resolve()
    p = run_directory(results, "model_1", str(raw))
    if p.is_dir():
        return p.resolve()
    raise FileNotFoundError(f"No existe la ejecucion: {raw}")


def _pair(run):
    run = Path(run).resolve()
    record = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    group, run_id = record["model_group"], record["run_id"]
    if group not in GROUPS or not record.get("integrated") or run.name != run_id:
        raise ValueError("Expected integrated prediction")
    results = run.parents[2]
    if run != run_directory(results, group, run_id).resolve():
        raise ValueError("Prediction directory does not match manifest")
    for g in GROUPS:
        path = run_directory(results, g, run_id)
        meta = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
        if meta["model_group"] != g or meta["run_id"] != run_id or not meta.get("integrated"):
            raise ValueError("Prediction peer identity mismatch")
        yield g, path, meta


def stored_prediction_artifact(root, relative):
    old = session_artifact(root, relative)
    new = session_artifact(root, figure_relative(relative))
    if old != new and old.exists() and new.exists():
        raise ValueError("Ambiguous stored prediction artifact")
    return old if old.exists() else new


@contextmanager
def integrated_view(run):
    run = Path(run)
    if (run / "prediction_manifest.json").is_file():
        yield run
        return
    with TemporaryDirectory(prefix="lithiumscope-report-") as temporary:
        view = Path(temporary) / run.name
        view.mkdir()
        for g, path, meta in _pair(run):
            for logical, item in meta["files"].items():
                source = stored_prediction_artifact(path, item["path"])
                target = session_artifact(view, logical)
                if target.exists() or not source.is_file() or file_sha256(source) != item["sha256"]:
                    raise ValueError(f"Prediction artifact integrity failure: {g}/{logical}")
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        yield view


def update_report(run, view):
    owner = next(p for g, p, _ in _pair(run) if g == "model_1")
    index_path = owner / "manifest.json"
    record = json.loads(index_path.read_text(encoding="utf-8"))
    changes = {}
    for logical in ("report.pdf", "prediction_manifest.json"):
        item = record["files"].get(logical, {"path": "joint/" + logical})
        path = session_artifact(owner, item["path"])
        changes[path] = path.read_bytes() if path.exists() else None
        record["files"][logical] = {**item, "sha256": file_sha256(view / logical)}
    changes[index_path] = index_path.read_bytes()
    try:
        for logical in ("report.pdf", "prediction_manifest.json"):
            target = session_artifact(owner, record["files"][logical]["path"])
            temp = target.with_name("." + target.name + "." + uuid4().hex + ".tmp")
            try:
                shutil.copyfile(view / logical, temp)
                temp.replace(target)
            finally:
                temp.unlink(missing_ok=True)
        write_json(index_path, record)
    except Exception:
        for path, old in changes.items():
            if old is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(old)
        raise
    return owner / "joint/report.pdf"


def publish_individual(results, group, frame, diagnostics, source, model):
    run_id = new_run_id("individual")
    destination = run_directory(results, group, run_id)
    results = Path(results)
    results.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".prediction-individual-", dir=results) as temporary:
        stage = Path(temporary) / run_id
        table = write_table(stage / "tables/predictions.csv", frame)
        detail = write_legacy_evidence_json(stage / "diagnostics.json", diagnostics)
        write_legacy_evidence_json(stage / "manifest.json", {
            "schema_version": 3, "run_id": run_id, "model_group": group,
            "mode": "individual", "integrated": False, "state": "complete",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "input": {"name": Path(source).name, "sha256": file_sha256(source)},
            "model": {"run_id": Path(model).parent.name, "sha256": file_sha256(model)},
            "files": {p.relative_to(stage).as_posix(): {"path": p.relative_to(stage).as_posix(),
                       "sha256": file_sha256(p)} for p in (table, detail)},
        })
        destination.parent.mkdir(parents=True, exist_ok=True)
        stage.rename(destination)
    return destination / "tables/predictions.csv"
