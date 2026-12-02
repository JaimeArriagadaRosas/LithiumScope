"""Reuse only a complete evaluation with matching scientific identity and intact outputs."""
from importlib.metadata import version
from pathlib import Path

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.core.execution.resume import build_training_signature
from ..preparation.evidence import checked_file,read
from .checkpoint import MANIFEST_SHA

ARTIFACTS={"fits.csv","predictions.csv","inner_selection.csv","summary.csv","segments.csv",
           "outer_predictions.csv","publication_overlap.csv","publication_overlap_summary.csv",
           "paired_fold_deltas.csv"}


def signature(source,algorithms,parameters):
    return canonical_json_hash({
        "preparation_manifest":MANIFEST_SHA,
        "training_signature":build_training_signature("model_1",source,("app","model_1")),
        "implementation":{p.name:file_sha256(p) for p in sorted(Path(__file__).parent.glob("*.py"))},
        "algorithms":list(algorithms),"parameters":parameters,
        "versions":{k:version(k) for k in ("numpy","pandas","scikit-learn","scipy","threadpoolctl")}})


def reusable(root,identity,total):
    for folder in sorted(Path(root).glob("evaluation_*"),reverse=True):
        try:
            manifest=read(folder/"manifest.json")
            if (manifest.get("signature")!=identity or manifest.get("state")!="complete"
                    or manifest.get("preparation_manifest_sha256")!=MANIFEST_SHA
                    or manifest.get("expected_fits")!=total or manifest.get("successful_fits")!=total
                    or manifest.get("promotion") is not False
                    or set(manifest.get("artifacts",{}))!=ARTIFACTS):
                continue
            for name,digest in manifest["artifacts"].items():
                checked_file(folder/name,digest)
            return folder
        except (OSError,ValueError,KeyError,TypeError):
            continue
    return None
