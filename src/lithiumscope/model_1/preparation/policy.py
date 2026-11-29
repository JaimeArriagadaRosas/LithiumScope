"""Explicit deterministic preparation policies; historical defaults remain unchanged."""
from dataclasses import dataclass

from lithiumscope.model_1.preparation.rock_taxonomy import ROCK_POLICY

CANDIDATE_POLICY = "m1_reported_metadata_v1"


@dataclass(frozen=True)
class PreparationPolicy:
    name: str
    csv_policy: str
    rock_policy: str
    preparation_version: int = 2
    qc_policy: str = "historical_anhydrous_bounds"
    censoring_policy: str = "historical_v2"
    grouping_policy: str = "historical_spatial"
    research_only: bool = True


def resolve_preparation_policy(name: str | None, version: int) -> PreparationPolicy | None:
    if name is None:
        return None
    if name != CANDIDATE_POLICY or version != 2:
        raise ValueError("Unknown or incompatible M1 preparation policy")
    return PreparationPolicy(CANDIDATE_POLICY, "whole_file_v1", ROCK_POLICY)
