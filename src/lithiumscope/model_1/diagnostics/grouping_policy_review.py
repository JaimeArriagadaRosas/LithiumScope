"""Compare spatial and conservative name-linked groups on the sealed candidate."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import pandas as pd
from sklearn.model_selection import GroupKFold

from lithiumscope.datasets.management.candidate_paths import candidate_root
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.datasets.management.snapshots import verify_snapshot
from lithiumscope.model_1.diagnostics.data_lifecycle import same_frame, _parity, _exclusions
from lithiumscope.model_1.preparation.policy import ANALYTICAL_POLICY, GROUPED_POLICY, resolve_preparation_policy
from lithiumscope.model_1.preparation.training_data import prepare_training_data
from lithiumscope.model_1.validation.identity_grouping import name_links, publication_sensitivity

VERSION = "157dac1f029576df2a803971fb6dd4d76dbb4d13ee8e3eb60666610af97b0736"
DATA_SHA = "093462406df09844711222144de8bb1c2d06fcc32f31957961d3246b5a7f5c82"


def split_feasibility(groups, folds=5):
    """Dry-run group splits without target or fitting; never save a training split."""
    dummy = [0] * len(groups)
    sizes = []
    for train, test in GroupKFold(n_splits=folds).split(dummy, groups=groups):
        a, b = groups.iloc[train], groups.iloc[test]
        if set(a) & set(b) or a.nunique() < folds:
            raise ValueError("Outer grouping or inner feasibility violation")
        inner_sizes = []
        for itrain, itest in GroupKFold(n_splits=folds).split([0] * len(a), groups=a):
            if set(a.iloc[itrain]) & set(a.iloc[itest]):
                raise ValueError("Inner grouping violation")
            inner_sizes.append(len(itest))
        sizes.append({"train_rows": len(train), "test_rows": len(test),
                      "train_groups": int(a.nunique()), "test_groups": int(b.nunique()),
                      "inner_test_sizes": inner_sizes})
    return sizes


def audit(folder, output_root):
    sealed = verify_snapshot(folder)
    if sealed["version_id"] != VERSION or sealed["data_sha256"] != DATA_SHA:
        raise ValueError("Reviewed analytical snapshot required")
    path = folder / "dataset.csv"
    baseline = prepare_training_data(path, preparation_policy=ANALYTICAL_POLICY)
    proposed = prepare_training_data(path, preparation_policy=GROUPED_POLICY)
    pairs = name_links(baseline.raw_frame, baseline.groups)
    groups = proposed.groups
    table = pd.DataFrame({"spatial_group": baseline.groups, "candidate_group": groups})
    pub_groups, pub_rows = publication_sensitivity(baseline.raw_frame, groups)
    links = [{"sample": name, "mamani_row": int(i), "georoc_row": int(j),
              "mamani_spatial": baseline.groups.at[i], "georoc_spatial": baseline.groups.at[j],
              "candidate_group": groups.at[i], "identity_certified": False}
             for name, i, j in pairs]
    checks = {
        "same_matrix": same_frame(baseline.x, proposed.x),
        "same_target": same_frame(baseline.y.to_frame("target"), proposed.y.to_frame("target")),
        "same_exclusions": same_frame(_exclusions(baseline), _exclusions(proposed)),
        "same_censoring": baseline.audit.censoring == proposed.audit.censoring,
        "same_schema_except_policy": replace(proposed.schema, preparation_policy=ANALYTICAL_POLICY) == baseline.schema,
        "all_name_pairs_grouped": all(groups.at[i] == groups.at[j] for _, i, j in pairs),
        "no_spatial_group_split": bool(table.groupby("spatial_group").candidate_group.nunique().eq(1).all()),
        "group_counts_reproduced": baseline.groups.nunique() == 244 and groups.nunique() == 239,
        "expected_name_pairs": len(pairs) == 279,
        "inference_parity": _parity(proposed),
    }
    if verify_snapshot(folder) != sealed:
        raise ValueError("Analytical snapshot changed")
    report = {"scope": "research_only_grouping_no_fits", "state": "passed" if all(checks.values()) else "review_required",
              "candidate_version": VERSION, "data_sha256": DATA_SHA,
              "policy": asdict(resolve_preparation_policy(GROUPED_POLICY, 2)), "checks": checks,
              "rows": len(groups), "predictors": len(proposed.x.columns),
              "spatial_groups": int(baseline.groups.nunique()), "candidate_groups": int(groups.nunique()),
              "name_pairs": len(pairs), "name_pairs_cross_spatial_groups": sum(
                  baseline.groups.at[i] != baseline.groups.at[j] for _, i, j in pairs),
              "changed_group_labels": int(groups.ne(baseline.groups).sum()),
              "largest_spatial_group": int(baseline.groups.value_counts().max()),
              "largest_candidate_group": int(groups.value_counts().max()),
              "georoc_publication_sensitivity": {"citation_codes": len(pub_rows),
                  "codes_spanning_candidate_groups": sum(r["groups"] > 1 for r in pub_rows),
                  "hypothetical_groups": int(pub_groups.nunique()),
                  "largest_hypothetical_group": int(pub_groups.value_counts().max())},
              "dry_run_nested_group_sizes": split_feasibility(groups),
              "fits": 0, "production_changed": False, "training_admission_authorized": False,
              "limitations": ["Name links are risk constraints, not certified physical identity",
                              "Same-source ambiguous names and cross-publication aliases remain under review",
                              "GEOROC citation-code stress scenario is not a full publication holdout",
                              "No persisted training folds; no estimator or encoder fitted"]}
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        staged = Path(temp) / destination.name
        staged.mkdir()
        table.assign(publication_stress_group=pub_groups).rename_axis("frozen_row").to_csv(staged / "group_mapping.csv")
        pd.DataFrame(links).to_csv(staged / "name_links.csv", index=False)
        pd.DataFrame(pub_rows).to_csv(staged / "publication_sensitivity.csv", index=False)
        (staged / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        artifacts = {p.name: file_sha256(p) for p in sorted(staged.iterdir())}
        (staged / "manifest.json").write_text(json.dumps({"artifacts": artifacts}, indent=2), encoding="utf-8")
        staged.rename(destination)
    return destination, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "analytical" / VERSION)
    args = parser.parse_args()
    folder, report = audit(args.candidate, RESULTS_DIR / "model_1/diagnostics/grouping_policy_review")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "passed" else 10


if __name__ == "__main__":
    raise SystemExit(main())
