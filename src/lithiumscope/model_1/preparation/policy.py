"""Explicit deterministic preparation policies; historical defaults remain unchanged."""
from dataclasses import dataclass

from lithiumscope.model_1.preparation.rock_taxonomy import ROCK_POLICY

CANDIDATE_POLICY = "m1_reported_metadata_v1"
ANALYTICAL_POLICY = "m1_reviewed_analytical_v1"
GROUPED_POLICY = "m1_grouped_analytical_v1"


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
    if name not in {CANDIDATE_POLICY, ANALYTICAL_POLICY, GROUPED_POLICY} or version != 2:
        raise ValueError("Unknown or incompatible M1 preparation policy")
    if name in {ANALYTICAL_POLICY, GROUPED_POLICY}:
        from lithiumscope.datasets.validation.chemistry.primary_overlay import QC_POLICY
        from lithiumscope.model_1.validation.identity_grouping import GROUPING_POLICY
        return PreparationPolicy(name, "whole_file_v1", ROCK_POLICY, qc_policy=QC_POLICY,
                                 censoring_policy="historical_v2_with_reviewed_primary_markers",
                                 grouping_policy=GROUPING_POLICY if name == GROUPED_POLICY else "historical_spatial")
    return PreparationPolicy(CANDIDATE_POLICY, "whole_file_v1", ROCK_POLICY)
