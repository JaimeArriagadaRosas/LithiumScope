"""Explicit conservative rules for structural utility; probes are exploratory only."""
import numpy as np
import pandas as pd
from itertools import combinations


def _mean(rows,key):
    return float(rows[key].mean())


def summarize(metrics):
    records=[]
    for (kind,arm),rows in metrics.groupby(["kind","arm"],sort=False):
        good=rows.loc[rows.state.eq("ok")]
        row={"kind":kind,"arm":arm,"partitions":len(rows),"valid_partitions":len(good)}
        if len(good)!=len(rows):
            row.update(decision="insufficient_evidence",reason="Incomplete or invalid alternatives")
        else:
            for key in good.select_dtypes(include="number").columns:
                if key not in ("outer_fold","inner_fold"):
                    row[key+"_mean"]=_mean(good,key)
            if kind=="features":
                sets=[set(x.split("|")) for x in good.selected_names]
                pairwise=[len(a&b)/len(a|b) for a,b in combinations(sets,2) if a|b]
                row["selection_jaccard_mean"]=float(np.mean(pairwise)) if pairwise else 1.
            decision,reason=structural_decision(kind,arm,good)
            row.update(decision=decision,reason=reason)
        records.append(row)
    return pd.DataFrame(records)


def structural_decision(kind,arm,rows):
    if kind=="population":
        if arm=="reference":
            return "recommended","Control: retains all original eligible observations"
        retained=_mean(rows,"real_retention")
        sites=_mean(rows,"site_retention")
        groups=_mean(rows,"group_retention")
        balance=_mean(rows,"weighted_class_ratio")-_mean(rows,"minority_ratio_before")
        spatial=_mean(rows,"group_share_before")-_mean(rows,"group_share_after")
        site=_mean(rows,"site_share_before")-_mean(rows,"site_share_after")
        if arm=="class_weighted" and balance>0 and retained==1:
            return "conditional","Improves weighted balance without removing real data; predictive benefit unverified"
        if arm in ("site_weighted","group_weighted","site_group_weighted") and retained==1 and (spatial>0 or site>0):
            return "recommended","Reduces concentration while retaining real data; structural utility only"
        if arm in ("group_capped","undersample") and (sites<.9 or groups<.95):
            return "discarded","Substantial loss of real site/group coverage under conservative review policy"
        if arm in ("group_capped","undersample","site_median"):
            return "conditional","Changes real population or labels; compare coverage and information loss"
        if arm in ("oversample","smote_group"):
            if balance<=0:
                return "discarded","No average weighted class-balance gain"
            return "conditional","Improves balance but adds dependent descriptors, not independent observations"
        return "insufficient_evidence","No clear structural gain under current criteria"
    if arm=="v4":
        return "recommended","Full input reference"
    if arm=="v4_deduplicated":
        return "recommended","Verified exact redundant aliases removed without loss of distinct descriptors"
    if arm=="ndre_robust":
        return "conditional","Clips extreme TRAIN NDRE values; physical validity and predictive gain not established"
    if arm=="pca48":
        if _mean(rows,"standardized_variance_retained")<.8:
            return "conditional","Compression retains less than 80% standardized variance; predictive utility unresolved"
        return "conditional","High variance retention is not proof of useful target information"
    if arm in ("kbest48","correlation_filter","v3_126"):
        return "conditional","Reduced dimension; examine rank signal and selection stability; predictive utility unresolved"
    return "insufficient_evidence","Unknown structural hypothesis"


def probe_decisions(summary,probes):
    """Paired final-inner evidence never establishes outer generalization."""
    if probes.empty:
        return summary
    control=probes.loc[probes.arm.eq("reference__v4")&probes.state.eq("ok")].set_index("inner_fold")
    for i,row in summary.iterrows():
        arm=row.arm+"__v4" if row.kind=="population" else "reference__"+row.arm
        if arm=="reference__v4":
            continue
        candidate=probes.loc[probes.arm.eq(arm)&probes.state.eq("ok")].set_index("inner_fold")
        if len(candidate)!=3 or len(control)!=3 or set(candidate.index)!=set(control.index):
            continue
        delta=candidate.auc-control.auc
        ap=candidate.ap-control.ap
        summary.loc[i,"probe_delta_auc"]=float(delta.mean())
        summary.loc[i,"probe_delta_ap"]=float(ap.mean())
        summary.loc[i,"probe_auc_wins"]=int((delta>0).sum())
        summary.loc[i,"probe_note"]="exploratory_support" if delta.mean()>0 and ap.mean()>=0 and (delta>0).sum()>=2 else "no_consistent_support"
    return summary
