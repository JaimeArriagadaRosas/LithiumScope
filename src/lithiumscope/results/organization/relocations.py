"""Resolve immutable M1 evidence recorded before reorganization."""

M1_RELOCATIONS = {'results/model_1/candidate_eda': 'results/model_1/experiments/data_sources/profiles', 'results/model_1/source_catalog': 'results/model_1/experiments/data_sources/catalog', 'results/model_1/expansion': 'results/model_1/experiments/expansion', 'results/model_1/final_data_preparation': 'results/model_1/data_preparation/preparation', 'results/model_1/final_treatment_evaluation': 'results/model_1/data_preparation/evaluation', 'results/model_1/final_data_closure': 'results/model_1/data_preparation/closure'}


def canonical_reference(relative: str) -> str:
    """Translate only a registered prefix, preserving artifact identity."""
    for previous, current in {**M1_RELOCATIONS, **GENERALIZATION_RELOCATIONS, **SIMULATION_RELOCATIONS, **TEST_RELOCATIONS}.items():
        if relative == previous or relative.startswith(previous + "/"):
            return current + relative[len(previous):]
    return relative


# Exact historical campaign identities; no old directories are produced.
GENERALIZATION_RELOCATIONS = {
    'results/generalization/model_1': 'results/model_1/experiments/generalization/screening',
    'results/generalization/model_1_refinement': 'results/model_1/experiments/generalization/refinement',
    'results/generalization/model_1_targeted': 'results/model_1/experiments/generalization/targeted',
    'results/generalization/model_1_balanced': 'results/model_1/experiments/generalization/balanced',
    'results/generalization/model_1_chen_profile': 'results/model_1/experiments/data_sources/profiles/chen_original',
    'results/generalization/model_1_chen_overlap_audit': 'results/model_1/experiments/data_sources/audits/chen_overlap',
    'results/generalization/model_1_directed_source_intake': 'results/model_1/experiments/data_sources/intake',
    'results/generalization/model_1_directed_transfer_preflight': 'results/model_1/experiments/data_sources/audits/transfer_preflight',
    'results/generalization/model_1_directed_whole_rock_audit': 'results/model_1/experiments/data_sources/audits/whole_rock',
    'results/generalization/model_1_meixner_identity_audit': 'results/model_1/experiments/data_sources/audits/meixner_identity',
    'results/generalization/model_1_expansion_academic': 'results/model_1/experiments/expansion/academic/bridge',
    'results/generalization/model_1_expansion_academic_refinement': 'results/model_1/experiments/expansion/academic/refinement',
    'results/generalization/model_1_expansion_academic_features': 'results/model_1/experiments/expansion/academic/features',
    'results/generalization/model_1_expansion_academic_final': 'results/model_1/experiments/expansion/academic/final',
    'results/generalization/model_1_expansion_feature_audit': 'results/model_1/experiments/expansion/features/audit',
    'results/generalization/model_1_expansion_linked_recovery': 'results/model_1/experiments/expansion/recovery/linked',
    'results/generalization/model_1_expansion_raw_recovery': 'results/model_1/experiments/expansion/recovery/raw',
    'results/generalization/model_1_expansion_transfer': 'results/model_1/experiments/expansion/transfer',
    'results/generalization/model_1_expansion_sensitivity': 'results/model_1/experiments/expansion/sensitivity',
    'results/generalization/model_1_expansion_nested': 'results/model_1/experiments/expansion/nested',
    'results/generalization/model_1_expansion_families': 'results/model_1/experiments/expansion/families',
    'results/generalization/model_1_enriched_augmentation': 'results/model_1/experiments/augmentation/enriched',
    'results/generalization/model_1_data_closure': 'results/model_1/experiments/augmentation/closure',
    'results/generalization/model_1_integral_training_losses': 'results/model_1/experiments/training_methods/losses',
    'results/generalization/model_1_integral_boosting_methods': 'results/model_1/experiments/training_methods/boosting',
    'results/generalization/model_1_integral_posttraining': 'results/model_1/experiments/integration/posttraining',
    'results/generalization/model_1_integral_stacking': 'results/model_1/experiments/integration/stacking',
    'results/generalization/model_1_integral_integration': 'results/model_1/experiments/integration/combined',
    'results/generalization/model_1_integral_spatial_recovery': 'results/model_1/experiments/integration/spatial_recovery',
    'results/generalization/model_1_oasis_like': 'results/model_1/experiments/benchmarks/oasis',
    'results/generalization/model_2': 'results/model_2/experiments/generalization/screening',
    'results/generalization/model_2_refinement': 'results/model_2/experiments/generalization/refinement',
}


SIMULATION_RELOCATIONS = {
    'results/scientific_simulations/m2_rededge_v4_20261113': 'results/model_2/experiments/representation/rededge_v4',
    'results/scientific_simulations/sentinel_methodology_20261112': 'results/model_2/experiments/representation/sentinel_methodology',
    'results/scientific_simulations/m2_phase_a_20261111': 'results/model_2/diagnostics/training/phase_a',
    'results/scientific_simulations/m2_phase_d_20261112': 'results/model_2/validation/external/physical_labels',
}

SIMULATION_RELOCATIONS.update({
    'results/scientific_simulations/academic_evidence': 'results/experiments/integrated/academic_evidence',
    'results/scientific_simulations/final_scope_closure': 'results/experiments/integrated/scope_closure',
    'results/scientific_simulations/external_geochemistry_audit': 'results/model_2/validation/external/geochemistry',
    'results/scientific_simulations/leakage_safe_m2': 'results/model_2/validation/leakage_control',
})

# Historical campaigns not present in this workspace; explicit future targets only.
SIMULATION_RELOCATIONS.update({
    'results/scientific_simulations/vnext_20261106': 'results/experiments/integrated/vnext_20261106',
    'results/scientific_simulations/m1_dual_diagnostics_20261113': 'results/model_1/diagnostics/dual_release',
    'results/scientific_simulations/m2_spectral_expansion_20261113': 'results/model_2/experiments/representation/spectral_expansion',
    'results/scientific_simulations/m2_phase_c_20261112': 'results/model_2/experiments/representation/phase_c',
    'results/scientific_simulations/m2_phase_e_20261112': 'results/model_2/experiments/representation/phase_e',
    'results/scientific_simulations/m2_spectral_overfit_20261112': 'results/model_2/experiments/representation/spectral_overfit',
    'results/scientific_simulations/m2_generalization_20261112': 'results/model_2/experiments/generalization/historical_spatial',
    'results/scientific_simulations/model2_manual_closure_smoke': 'results/model_2/validation/manual_closure',
    'results/scientific_simulations/georoc_evidence_v1': 'results/model_2/validation/external/georoc_evidence',
    'results/scientific_simulations/georoc_registered_v1': 'results/model_2/validation/external/georoc_registered',
    'results/scientific_simulations/batch_m1': 'results/model_1/experiments/robustness/batch_m1',
    'results/scientific_simulations/batch_m2': 'results/model_2/experiments/robustness/batch_m2',
    'results/scientific_simulations/model_1': 'results/model_1/experiments/robustness/single',
    'results/scientific_simulations/model_2': 'results/model_2/experiments/robustness/single',
    'results/scientific_simulations/sentinel2_real': 'results/model_2/experiments/robustness/sentinel2_real',
    'results/scientific_simulations/controlled_spatial': 'results/model_2/experiments/robustness/controlled_spatial',
    'results/scientific_simulations/campaign_2025': 'results/model_2/experiments/robustness/campaign_2025',
    'results/scientific_simulations/seasonal_2024': 'results/model_2/experiments/robustness/seasonal_2024',
    'results/scientific_simulations/temporal_multiscene': 'results/model_2/experiments/robustness/temporal_multiscene',
    'results/scientific_simulations/seasonal_comparison_2024_2025': 'results/model_2/experiments/robustness/seasonal_comparison_2024_2025',
})


TEST_RELOCATIONS = {
    'results/tests/20261125T024445Z_034a31c52bc94b459016201c1ee9a16c': 'results/tests/validation/runs/20261125T024445Z_034a31c52bc94b459016201c1ee9a16c',
    'results/tests/20261126T134316Z_1ea2e39ed99445b38a9749b46d030b8b': 'results/tests/validation/runs/20261126T134316Z_1ea2e39ed99445b38a9749b46d030b8b',
    'results/tests/20261126T135021Z_9fef752595a24d18817227676b5cf16d': 'results/tests/validation/runs/20261126T135021Z_9fef752595a24d18817227676b5cf16d',
    'results/tests/20261126T143344Z_d13f9d7678c449f1825f87304e2c897c': 'results/tests/validation/runs/20261126T143344Z_d13f9d7678c449f1825f87304e2c897c',
    'results/tests/20261128T120137Z_93730df54b214f699ead8d9323553997': 'results/tests/validation/runs/20261128T120137Z_93730df54b214f699ead8d9323553997',
    'results/tests/20261128T123002Z_a597e295fabf497ea0cd62a421390fcd': 'results/tests/validation/runs/20261128T123002Z_a597e295fabf497ea0cd62a421390fcd',
    'results/tests/20261128T134658Z_0a32faa25b9846d48e6a50237ae8b5d6': 'results/tests/validation/runs/20261128T134658Z_0a32faa25b9846d48e6a50237ae8b5d6',
    'results/tests/20261128T173441Z_b2118ece784b4d349a15f3ff779b6318': 'results/tests/validation/runs/20261128T173441Z_b2118ece784b4d349a15f3ff779b6318',
}
