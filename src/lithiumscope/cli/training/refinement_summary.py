"""Read only sealed campaign evidence for the terminal closing summary."""
from pathlib import Path


def show_campaign_summary(directory):
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader

    from lithiumscope.model_1.fine_tuning.storage_layout import BASE, area, artifact, verified_digest
    from lithiumscope.results.organization.relocations import canonical_reference

    reader = Reader(PROJECT_ROOT)
    directory = Path(directory).resolve(strict=True)
    base = reader.root / BASE
    if directory.parent != area(base, "summary") or not directory.name.startswith("summary_"):
        raise ValueError("Unexpected consolidated campaign directory")
    manifest = reader.json(directory / "manifest.json")
    report = reader.json(directory / "summary.json", manifest["outputs"]["summary.json"])
    if (manifest["report"] != report or report["state"] != "complete"
            or any(report[k] is not False for k in ("promotion", "release_eligible", "full_cohort_fit",
                                                    "direct_comparability", "independent_holdout"))):
        raise ValueError("Unexpected consolidated campaign report")

    def read_table(run_key, prefix, filename):
        name = report[run_key]
        if not name.startswith(prefix) or Path(name).name != name or "/" in name or chr(92) in name:
            raise ValueError("Invalid campaign run identity")
        path = artifact(base, prefix.rstrip("_"), name) / "evidence" / filename
        return reader.csv(path, verified_digest(report["inputs"], path.relative_to(reader.root).as_posix(), canonical_reference))

    spatial = read_table("spatial_run", "spatial_", "ranking.csv")
    academic = read_table("academic_run", "academic_", "summary.csv")
    reader.verify()
    print("\n05 CONSOLIDACIÓN CIENTÍFICA")
    print("=" * 72)
    print("ESPACIAL | medias de folds exteriores")
    print(spatial[["algorithm", "rmse_mean", "mae_mean", "r2_mean"]].to_string(
        index=False, float_format=lambda value: f"{value:.4f}"))
    print("\nACADÉMICO | medias de folds; MAE global OOF")
    print(academic[["variant_id", "role", "rmse_mean", "global_mae", "r2_mean"]].to_string(
        index=False, float_format=lambda value: f"{value:.4f}"))
    print("\nNominado de desarrollo espacial: " + (report["spatial_nominee"] or "ninguno"))
    targets = report["academic_numeric_target_candidates"]
    print("Objetivos académicos numéricos alcanzados: " + (", ".join(targets) if targets else "ninguno"))
    print("Referencia: RMSE < 5.361 ppm y R² > 0.499; protocolos/poblaciones no equivalentes.")
    print("Promoción automática: NO | Holdout independiente: NO")
    print(f"Informe: {directory / 'development_report.xlsx'}")
    print("=" * 72)


if __name__ == "__main__":
    import argparse
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.storage_layout import BASE, artifact

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary_id")
    args = parser.parse_args()
    show_campaign_summary(artifact(PROJECT_ROOT / BASE, "summary", args.summary_id))
