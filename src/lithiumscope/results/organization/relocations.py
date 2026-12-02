"""Resolve immutable M1 evidence recorded before reorganization."""

M1_RELOCATIONS = {'results/model_1/candidate_eda': 'results/model_1/experiments/data_sources/profiles', 'results/model_1/source_catalog': 'results/model_1/experiments/data_sources/catalog', 'results/model_1/expansion': 'results/model_1/experiments/expansion', 'results/model_1/final_data_preparation': 'results/model_1/data_preparation/preparation', 'results/model_1/final_treatment_evaluation': 'results/model_1/data_preparation/evaluation', 'results/model_1/final_data_closure': 'results/model_1/data_preparation/closure'}


def canonical_reference(relative: str) -> str:
    """Translate only a registered prefix, preserving artifact identity."""
    from lithiumscope.results.organization.run_paths import canonical_eda_reference
    relative = canonical_eda_reference(relative)
    from pathlib import PurePosixPath
    from lithiumscope.core.execution.checkpoint_paths import checkpoint_subdirectory
    parts = PurePosixPath(relative).parts
    if len(parts) >= 4 and parts[-3] == "checkpoints":
        child = checkpoint_subdirectory(parts[-1])
        if child:
            relative = "/".join((*parts[:-1], child, parts[-1]))
    prior = "results/model_1/experiments/expansion/features/audit"
    if relative == prior or relative.startswith(prior + "/"):
        return "results/model_1/experiments/expansion/feature_audit" + relative[len(prior):]
    from lithiumscope.core.reproducibility.cache_layout import cache_relative
    import re
    for prefix in ("results/model_1/experiments/expansion/", "results/model_1/expansion/"):
        if relative.startswith(prefix):
            remainder = relative[len(prefix):]
            if re.fullmatch(r"[0-9]{8}T[0-9]{6}_[0-9a-f]{8}", remainder.split("/")[0]):
                return "results/model_1/experiments/expansion/runs/" + remainder
    if len(parts) >= 3 and parts[:2] == ("results", "model_2"):
        parent = parts[-2]
        if (parent in {"scene_metadata", "stac_item_cache", "stac_cache"} and "experiments" in parts
                and parts[-1].endswith(".json")) or (
                parent == "patches" and "rededge_v4" in parts and re.fullmatch(r"[0-9a-f]{22}\.(?:json|npy)", parts[-1])):
            return "/".join((*parts[:-1], *cache_relative(parts[-1], digits=2 if parent == "patches" else 1).parts))
    if relative in SPLIT_ARTIFACT_RELOCATIONS:
        relative = SPLIT_ARTIFACT_RELOCATIONS[relative]
    from lithiumscope.results.organization.figure_paths import figure_relative
    figure_parts = PurePosixPath(relative).parts
    if (len(figure_parts) == 6 and figure_parts[0] == "results"
            and figure_parts[1] in {"model_1", "model_2"} and figure_parts[2] == "predictions"):
        return "/".join((*figure_parts[:4], figure_relative("/".join(figure_parts[4:]))))
    for previous, current in {**M1_RELOCATIONS, **GENERALIZATION_RELOCATIONS, **SIMULATION_RELOCATIONS, **TEST_RELOCATIONS, **FINE_TUNING_RELOCATIONS}.items():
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
    'results/generalization/model_1_expansion_feature_audit': 'results/model_1/experiments/expansion/feature_audit',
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


# Exact paths of split executions retained by the verified storage migration.
# Never infer a relocation for unregistered runs or missing sibling artifacts.
SPLIT_ARTIFACT_RELOCATIONS = {
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/inputs/demonstration_cases.csv': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/inputs/demonstration_cases.csv',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/model_1/predictions.csv': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/tables/predictions.csv',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/model_2/predictions.csv': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/tables/predictions.csv',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/joined_cases.csv': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/cross_model/joined_cases.csv',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/correlations.csv': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/cross_model/correlations.csv',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/concordance.csv': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/cross_model/concordance.csv',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/training_vs_external.csv': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/training_vs_external.csv',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/evaluation.xlsx': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/evaluation.xlsx',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/report.pdf': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/report.pdf',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/interpretation.txt': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/interpretation.txt',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/maps/sample_locations.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/cross_model/figures/maps/sample_locations.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/maps/model_results_map.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/cross_model/figures/maps/model_results_map.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/model_1_vs_model_2_score.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/cross_model/figures/model_1_vs_model_2_score.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/model_1_vs_model_2_ood.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/joint/cross_model/figures/model_1_vs_model_2_ood.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/li_real_vs_model_1.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/prediction/li_real_vs_model_1.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/model_1_absolute_error_by_case.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/prediction/model_1_absolute_error_by_case.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/model_1_ood_by_case.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/applicability/model_1_ood_by_case.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_1_feature_missingness.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_1_feature_missingness.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_1_lithium_distribution.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_1_lithium_distribution.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_1_lithium_distribution_log.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_1_lithium_distribution_log.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_1_sample_locations.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_1_sample_locations.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_1_target_correlations.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_1_target_correlations.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_1_target_tails_by_source.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_1_target_tails_by_source.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/research_georoc_andean_202609_coordinates.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/research/research_georoc_andean_202609_coordinates.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/research_georoc_andean_202609_lithium_distribution.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/research/research_georoc_andean_202609_lithium_distribution.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/research_georoc_felsic_rocks_coordinates.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/research/research_georoc_felsic_rocks_coordinates.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/research_georoc_felsic_rocks_lithium_distribution.png': 'results/model_1/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/research/research_georoc_felsic_rocks_lithium_distribution.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/sentinel_inputs.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/prediction/sentinel_inputs.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/li_real_vs_model_2_score.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/prediction/li_real_vs_model_2_score.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/model_2_score_by_case.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/prediction/model_2_score_by_case.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/model_2_ood_by_case.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/applicability/model_2_ood_by_case.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_2_feature_missingness.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_2_feature_missingness.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_2_lithium_distribution.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_2_lithium_distribution.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_2_lithium_distribution_log.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_2_lithium_distribution_log.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_2_sample_locations.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_2_sample_locations.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_2_scene_cloud_vs_local_validity.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_2_scene_cloud_vs_local_validity.png',
    'results/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/cross_model/figures/eda_model_2_target_correlations.png': 'results/model_2/predictions/demonstration_20261126_112915_m0300_b46807c2fcda/figures/eda/eda_model_2_target_correlations.png',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_1/release/single/scenario_metrics.csv': 'results/model_1/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/release/single/scenario_metrics.csv',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_1/release/batch/batch_m1.csv': 'results/model_1/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/release/batch/batch_m1.csv',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_1/release/batch/summary.json': 'results/model_1/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/release/batch/summary.json',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_1/candidate/single/scenario_metrics.csv': 'results/model_1/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/candidate/single/scenario_metrics.csv',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_1/candidate/batch/batch_m1.csv': 'results/model_1/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/candidate/batch/batch_m1.csv',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_1/candidate/batch/summary.json': 'results/model_1/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/candidate/batch/summary.json',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_1/paired_stress.csv': 'results/model_1/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/paired_stress.csv',
    'results/scientific_simulations/version_comparisons/20261126T141852_5f6cc5d4/model_1/comparison.json': 'results/model_1/validation/version_comparisons/20261126T141852_5f6cc5d4/comparison.json',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_2/release/descriptor_stress.csv': 'results/model_2/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/release/descriptor_stress.csv',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_2/release/descriptor_summary/summary.json': 'results/model_2/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/release/descriptor_summary/summary.json',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_2/candidate/descriptor_stress.csv': 'results/model_2/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/candidate/descriptor_stress.csv',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_2/candidate/descriptor_summary/summary.json': 'results/model_2/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/candidate/descriptor_summary/summary.json',
    'results/scientific_simulations/sim_20261125T184350_257311Z_cf432f7c/model_2/paired_descriptor_summary.csv': 'results/model_2/experiments/robustness/sim_20261125T184350_257311Z_cf432f7c/paired_descriptor_summary.csv',
    'results/scientific_simulations/version_comparisons/20261126T141852_5f6cc5d4/model_2/comparison.json': 'results/model_2/validation/version_comparisons/20261126T141852_5f6cc5d4/comparison.json',
}


# Exact immutable phase-6 identities; never rewrite their manifests.
FINE_TUNING_RELOCATIONS = {
    "results/model_1/fine_tuning/academic_887354853c592391bf3f": "results/model_1/fine_tuning/runs/academic/academic_887354853c592391bf3f",
    "results/model_1/fine_tuning/diagnosis_20261128T181658Z_b30f7f5e": "results/model_1/fine_tuning/diagnostics/diagnosis_20261128T181658Z_b30f7f5e",
    "results/model_1/fine_tuning/preflight_02c2a7d8d05463dd": "results/model_1/fine_tuning/preflights/preflight_02c2a7d8d05463dd",
    "results/model_1/fine_tuning/preflight_d34a12ecef829f21": "results/model_1/fine_tuning/preflights/preflight_d34a12ecef829f21",
    "results/model_1/fine_tuning/preflight_ef79235640c5a09e": "results/model_1/fine_tuning/preflights/preflight_ef79235640c5a09e",
    "results/model_1/fine_tuning/spatial_37cbd70d2459084cb71c": "results/model_1/fine_tuning/runs/spatial/spatial_37cbd70d2459084cb71c",
    "results/model_1/fine_tuning/summary_a88d9481e442af0ebd79": "results/model_1/fine_tuning/summaries/summary_a88d9481e442af0ebd79"
}
