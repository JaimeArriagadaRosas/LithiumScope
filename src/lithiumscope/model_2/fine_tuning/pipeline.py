"""Direct M2 fine-tuning entry point. No data preparation, acquisition or full competition."""
from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.paths import PROJECT_ROOT
from .policy import validate_policy


def run_candidate_refinement(device):
    from lithiumscope.runtime.preboot import require_full_training_environment
    from lithiumscope.model_2.training.competition import run_model_2_competition
    require_full_training_environment("model_2")
    config=load_config("model_2_fine_tuning")
    if config.get("final_evaluation",{}).get("enabled"):
        from lithiumscope.model_2.final_evaluation.pipeline import run_final_evaluation
        return run_final_evaluation(device,config)
    policy=validate_policy(config)
    source=PROJECT_ROOT/load_config("model_2")["training"]["manifest_path"]
    return run_model_2_competition(source,device,refinement={
        "reference_run":config["reference"]["run_id"],"policy":policy})
