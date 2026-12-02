"""Explicit finite final evaluation policy; no new data or broad optimization."""
import math


def validate_final_policy(cfg):
    p=dict(cfg["final_evaluation"])
    if type(p["enabled"]) is not bool or not isinstance(p["refined_run"],str):
        raise ValueError("Invalid final evaluation activation or reference")
    if p["geographic_weights"]!=[0.,.25,.5,.75]:
        raise ValueError("Final evaluation requires four predefined geographic weights")
    for k in ("auc_tolerance","ap_tolerance","brier_tolerance","operating_ba_tolerance",
              "min_auc_gain","min_ap_gain","min_operating_gain","historical_ap_tolerance"):
        value=p[k]
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not 0<=value<=.03:
            raise ValueError("Invalid final selection tolerance: "+k)
    return p
