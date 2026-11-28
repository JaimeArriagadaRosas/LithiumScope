"""Read legacy lineage for review only; never synthesize missing historical hashes."""
from pathlib import Path
import re

from ..source_studies.historical_evidence import verify_manifest
from .evidence import BASE_SHA, checked_file, read

LEGACY_MERGE_SHA = "9e583d4cc6f7e8add60e85d8274526aa04f34a0ff7a60670539ec54f7d49e8a8"
RAW_REVIEW = "generalization/model_1_expansion_raw_recovery/20261126T162820_54d9553f"
RAW_REVIEW_SHA = "3911c5b0abd24a7fda6b8cf7d47cb88242b1d370525cc2d45e3795c6f8102730"


def basename(name):
    return str(name).replace(chr(92),"/").rsplit("/",1)[-1]


def _add_hash(hashes,name,digest):
    if not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest):
        raise ValueError("Invalid recorded source digest")
    hashes.setdefault(basename(name),set()).add(digest)


def lineage(root, settings, results_root):
    """Return expected bytes and the strength of their historical provenance."""
    root=Path(root)
    merge_path=root/settings["audit_path"]
    merge=read(merge_path)
    hashes={}
    if any(k in merge for k in ("combined_sha256","harmonized_sha256","base_sha256")):
        # A partially populated or inconsistent modern record must not fall
        # back to the legacy exception.
        if merge["combined_sha256"]!=BASE_SHA:
            raise ValueError("Historical merge belongs to another source")
        harmonized=checked_file(root/settings["harmonized_path"],merge["harmonized_sha256"])
        ingest=read(harmonized.with_suffix(".audit.json"))
        if ingest["output_sha256"]!=merge["harmonized_sha256"]:
            raise ValueError("Historical ingestion belongs to another harmonized view")
        for name,digest in ingest["source_sha256"].items():
            _add_hash(hashes,name,digest)
        return hashes,"hash_linked_merge_and_ingestion"
    # The user-supplied legacy audit has no hashes of its inputs or output.
    # Bind this exception to its exact observed bytes, and to an independently
    # pinned archival review tied to the frozen combined dataset.
    checked_file(merge_path,LEGACY_MERGE_SHA)
    folder=Path(results_root)/RAW_REVIEW
    archive=verify_manifest(folder,RAW_REVIEW_SHA)
    if archive.get("source_sha256")!=BASE_SHA or archive.get("scope")!="m1_raw_measurements_recovery":
        raise ValueError("Legacy raw review belongs to another cohort")
    if "raw_inventory.json" not in archive["outputs"]:
        raise ValueError("Archived raw inventory not authenticated")
    declared={basename(name) for name in merge["georoc_files"]}
    for row in read(folder/"raw_inventory.json"):
        if row["file"] in declared and row["state"] in {"verified","raw_hash_unverified"}:
            _add_hash(hashes,row["file"],row["sha256"])
    if set(hashes)!=declared or any(len(v)!=1 for v in hashes.values()):
        raise ValueError("No unique archived observed digest for historical partition")
    # Matching these bytes proves that we inspect the same previously observed
    # file, NOT that it produced the combined dataset in the historical merge.
    return hashes,"archived_observed_bytes_unverified_merge"
