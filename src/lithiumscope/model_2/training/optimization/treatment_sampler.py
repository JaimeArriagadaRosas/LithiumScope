"""Four comparable startup trials within the existing Optuna budget."""
import math

def make_sampler(seed,*,prefer_deduplicated=False):
    from optuna.samplers import TPESampler
    from optuna.distributions import CategoricalDistribution,FloatDistribution,IntDistribution
    from lithiumscope.model_2.training.preprocessing.population_treatment import POPULATIONS,REPRESENTATIONS

    class TreatmentSampler(TPESampler):
        def infer_relative_search_space(self,study,trial):
            return {} if trial.number<4 else super().infer_relative_search_space(study,trial)

        def sample_independent(self,study,trial,param_name,param_distribution):
            if trial.number>=4:
                return super().sample_independent(study,trial,param_name,param_distribution)
            if param_name=="population_treatment":
                return POPULATIONS[trial.number//2]
            if param_name=="spectral_treatment":
                return REPRESENTATIONS[(1-trial.number%2) if prefer_deduplicated else trial.number%2]
            d=param_distribution
            if isinstance(d,CategoricalDistribution):
                return d.choices[len(d.choices)//2]
            if isinstance(d,(FloatDistribution,IntDistribution)):
                mid=math.sqrt(d.low*d.high) if d.log else (d.low+d.high)/2
                if d.step is not None:
                    mid=d.low+round((mid-d.low)/d.step)*d.step
                mid=min(d.high,max(d.low,mid))
                return int(mid) if isinstance(d,IntDistribution) else float(mid)
            raise ValueError("Unsupported targeted startup distribution")

    return TreatmentSampler(seed=seed,n_startup_trials=4)
