"""Bounded research inventory; a catalogue record is not an admitted label."""
from pathlib import Path

from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.results.eda_artifacts import verify_eda
import json
from lithiumscope.core.configuration.loading import load_config

# Sources beyond M1. Large/heterogeneous collections require explicit intake, not an automatic bulk download.
CATALOG = (
    ("sarchi_puna_2023","https://doi.org/10.1594/PANGAEA.954626","surface samples; separate solid rocks from fluids, salts and sediment"),
    ("gard_whole_rock_2019","https://doi.org/10.5281/zenodo.2592822","global compilation; regional subset, sample-reference joins and GEOROC/Mamani overlap required"),
    ("mcgee_carran_2025","https://doi.org/10.60520/IEDA/113990","southern Chile volcanic field; Li, sample coordinates and vegetation/domain transfer must be checked"),
    ("la_negra_2026","https://doi.org/10.6084/m9.figshare.32181333","five rock sites; partial aqua regia method; review rather than assume comparable total Li"),
    ("georoc_andean_202609","https://doi.org/10.25625/PVFZCE","historical overlap and location provenance"),
    ("georoc_felsic_rocks","https://doi.org/10.25625/2JETOA","exclude intraplate transfer unless explicitly studied"),
    ("meixner_2020","https://doi.org/10.1007/s00126-019-00915-2","natural rock samples only; verify site linkage"),
    ("chen_global_arcs_2020","https://doi.org/10.1038/s41467-020-19106-z","Andean subset only; likely GEOROC overlap"),
    ("fernandez_turiel_2020","https://doi.org/10.20350/DIGITALCSIC/10527","whole rock only; verify actual Li measurement"),
    ("macusani_2025","https://doi.org/10.60520/IEDA/113778","ore-rich transfer domain; duplicate/publication review"),
)


def previous_m1_profile(key):
    """Read only integrity-verified derived profiles; not a substitute for original source admission."""
    root = RESULTS_DIR/"model_1"/"experiments"/"data_sources"/"profiles"/key
    filename = "candidate_view.csv" if key.startswith("georoc_") else "review_rows.csv"
    for run in sorted(root.glob("eda_*"),reverse=True):
        try:
            record = json.loads((run/"manifest.json").read_text(encoding="utf-8"))
            path = run/"tables"/filename
            if (record.get("source_key")==key and path.is_file()
                    and verify_eda(run,record["signature"])):
                return path
        except (OSError,ValueError,KeyError,TypeError):
            continue
    return None


def local_sources(root=PROJECT_ROOT):
    from lithiumscope.datasets.management.sources.local import local_training_source

    root = Path(root)
    cfg = load_config("model_2")["training"]
    items = []
    try:
        base = local_training_source("model_1")
    except (OSError, ValueError, RuntimeError, KeyError):
        base = None
    items.append(("m1_combined", None, "source of potential sites, not a new independent dataset", base))
    expanded=root / cfg["expansion"]["output_manifest_path"]
    recovery=root / cfg["expansion"]["state_dir"] / "valid_new_samples.csv"
    items.append(("georoc_77", None, "previous expanded manifest or provisional acquisition ledger; never rebuild frozen data",
                  expanded if expanded.is_file() or not recovery.is_file() else recovery))
    for key, doi, note in CATALOG:
        path = root/"data/raw/model_2/research"/key/"candidates.csv"
        if not path.is_file() and key in {"georoc_andean_202609","georoc_felsic_rocks","meixner_2020",
                                         "chen_global_arcs_2020","fernandez_turiel_2020","macusani_2025"}:
            prior = previous_m1_profile(key)
            if prior is not None:
                path = prior
                note += "; verified M1 derived profile only, not complete original intake"
        items.append((key, doi, note, path))
    return items
