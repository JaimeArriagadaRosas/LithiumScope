"""Structural regression contracts for spawn and relocated scientific fingerprints."""
import ast
from pathlib import Path
from lithiumscope.core.execution.resume import _scientific_code_files

def test_spawn_entrypoint_does_not_bootstrap_dependencies_on_import():
    root=next(parent for parent in Path(__file__).resolve().parents if (parent / "pyproject.toml").is_file())
    tree=ast.parse((root/"main.py").read_bytes())
    assert not any(isinstance(node,ast.ImportFrom) and node.module=="lithiumscope.runtime.dependencies" for node in tree.body)
    assert any(isinstance(node,ast.FunctionDef) and node.name=="launch" for node in tree.body)

def test_relocated_scientific_contracts_remain_in_fingerprint():
    for model in ("model_1","model_2"):
        files={p.as_posix() for p in _scientific_code_files(model)}
        for suffix in ("core/reproducibility/__init__.py","core/reproducibility/hashing.py",
                       "core/scientific/evaluation/regression_metrics.py","core/scientific/evaluation/classification_metrics.py"):
            assert any(p.endswith(suffix) for p in files)
        assert any(p.endswith(f"{model}/training/competition.py") for p in files)
        assert any(p.endswith(f"{model}/evaluation/selection.py") for p in files)


def test_evaluation_inputs_bind_run_selection_to_checkpoint_runtime(tmp_path, monkeypatch):
    import json
    import numpy as np
    import pandas as pd
    from lithiumscope.core.reproducibility import canonical_json_hash
    from lithiumscope.core.reproducibility import checkpoint_identity as identity
    from lithiumscope.core.execution.checkpoints import FoldCheckpointStore
    import pytest

    monkeypatch.setattr(identity, "_package_versions", lambda: {"numpy": "test"})
    x = pd.DataFrame({"a": [1., 2., 3., 4.]})
    y = pd.Series([2., 3., 4., 5.])
    splits = [(np.array([0, 1]), np.array([2, 3])), (np.array([2, 3]), np.array([0, 1]))]
    args = dict(x=x, y=y, groups=None, splits=splits, policy={"device": "cpu"})
    signature = canonical_json_hash(identity.evaluation_inputs(**args))
    root = tmp_path / "checkpoints"
    root.mkdir()
    (tmp_path / "run.json").write_text(json.dumps({"summary": {"training_signature": signature}}))
    first = identity.evaluation_identity(root, **args)
    FoldCheckpointStore(root, "xgboost", identity=first)
    assert identity.evaluation_identity(root, **args) == first
    FoldCheckpointStore(root, "xgboost", identity=first)
    assert canonical_json_hash(identity.evaluation_inputs(**{**args, "policy": {"device": "cuda"}})) != signature
    monkeypatch.setattr(identity, "_package_versions", lambda: {"numpy": "changed"})
    assert canonical_json_hash(identity.evaluation_inputs(**args)) != signature
    with pytest.raises(ValueError, match="different evaluation identity"):
        FoldCheckpointStore(root, "xgboost", identity=identity.evaluation_identity(root, **args))
