"""Evaluate frozen spectral and train-only fused arms on identical archived outer cases."""
import numpy as np
import pandas as pd

from lithiumscope.core.scientific.evaluation.classification_metrics import classification_metrics
from lithiumscope.model_2.fine_tuning.reference import FAMILIES,GEO,oof_path,check_oof_identity
from lithiumscope.model_2.representation_names import spectral_name
from lithiumscope.model_2.training.factory import get_label
from lithiumscope.results.atomic_exports import write_json,write_table
from .reference import read_inner
from .geography import GeographicReference,geo_inner_oof
from .fusion import learn_fusion,freeze


def arm_name(stage,family):
    return f"{stage}_{family}"


def label_for(arm):
    if arm==GEO:
        return "Referencia geográfica (vecino TRAIN más cercano)"
    stage,family=arm.split("_",1)
    return f"{get_label(family)} — "+{"original":"entrenamiento","refined":"refinado","hybrid":"espectral-geográfico"}[stage]


def _metrics(arm,table,fold,extra=None):
    m=classification_metrics(table.y_true,table.prospectivity_score)
    cut=float(table.operating_threshold.iloc[0])
    if not np.allclose(table.operating_threshold,cut):
        raise ValueError("Multiple operating thresholds in a held-out fold")
    op=classification_metrics(table.y_true,table.prospectivity_score,threshold=cut)
    return {"algorithm":arm,"fold":fold,**m,
        **{f"operating_{k}":op[k] for k in ("balanced_accuracy","recall","precision","f1","specificity")},
        "operating_threshold":cut,**(extra or {})}


def _copy_arm(context,run,stage,family,manifest,data,rows):
    table=pd.read_csv(oof_path(run,family))
    check_oof_identity(table,manifest,data)
    arm=arm_name(stage,family)
    folds=pd.read_csv(run/"tables"/f"fold_metrics_{family}.csv").set_index("fold")
    for number in range(1,len(data.scientific_folds)+1):
        sub=table.loc[table.outer_fold.eq(number)]
        archived=folds.loc[number]
        rows.append(_metrics(arm,sub,number,{"spectral_treatment_name":spectral_name(archived.spectral_treatment),
            "spectral_train_test_gap":float(archived.gap_roc_auc)}))
    write_table(context.tables/f"oof_predictions_{arm}.csv",table)


def evaluate_archived(context,original,refined,manifest,data,policy,refinement_policy,inner_folds):
    rows=[];selection=[];inner_tables=[];geo_parts=[]
    geo_original=pd.read_csv(oof_path(refined,GEO))
    check_oof_identity(geo_original,manifest,data)
    for family in FAMILIES:
        _copy_arm(context,original,"original",family,manifest,data,rows)
        _copy_arm(context,refined,"refined",family,manifest,data,rows)
        spectral=pd.read_csv(oof_path(refined,family))
        arm=arm_name("hybrid",family)
        parts=[]
        for number,fold in enumerate(data.scientific_folds,1):
            train,inner=read_inner(refined,family,number,fold,manifest,data,inner_folds)
            inner=geo_inner_oof(manifest,inner)
            geo=GeographicReference().fit(manifest.iloc[train],(manifest.Li_icpms.iloc[train]>=fold.label_threshold_ppm).astype(int))
            test=fold.test_idx
            geo_test,dist=geo.score(manifest.iloc[test])
            if not np.allclose(geo_test,geo_original.prospectivity_score.iloc[test],rtol=0,atol=1e-12):
                raise ValueError("Recomputed geographic reference differs from archived outer predictions")
            fusion=learn_fusion(inner,train,test,policy,refinement_policy)
            sub=spectral.iloc[test].copy()
            sub["spectral_score"]=sub.prospectivity_score
            sub["geographic_score"]=geo_test
            sub["nearest_train_m"]=dist
            sub["geographic_weight"]=fusion.weight
            sub["fusion_calibration"]=fusion.evidence["calibration"]
            sub["prospectivity_score"]=fusion.score(sub.spectral_score,geo_test)
            sub["operating_threshold"]=fusion.threshold
            sub["predicted_class_0_5"]=(sub.prospectivity_score>=.5).astype(int)
            sub["predicted_class_operating"]=(sub.prospectivity_score>=fusion.threshold).astype(int)
            rows.append(_metrics(arm,sub,number,{"geographic_weight":fusion.weight,"fusion_calibration":fusion.evidence["calibration"]}))
            parts.append(sub)
            selection.append({"algorithm":arm,"outer_fold":number,**fusion.evidence})
            inner_tables.append(inner.assign(algorithm=arm,outer_fold=number,fused_score=fusion.inner_scores))
            if family==FAMILIES[0]:
                gcut=freeze(inner,inner.geographic_score,train,test).selection.threshold
                g=geo_original.iloc[test].copy()
                g["operating_threshold"]=gcut
                g["predicted_class_operating"]=(g.prospectivity_score>=gcut).astype(int)
                rows.append(_metrics(GEO,g,number))
                geo_parts.append(g)
            print(f"  {label_for(arm)} | fold {number}/{len(data.scientific_folds)} | geografía={fusion.weight:.0%} | AUC={rows[-2 if family==FAMILIES[0] else -1]['roc_auc']:.4f}",flush=True)
        result=pd.concat(parts).sort_values("row_position").reset_index(drop=True)
        check_oof_identity(result,manifest,data)
        write_table(context.tables/f"oof_predictions_{arm}.csv",result)
    write_table(context.tables/f"oof_predictions_{GEO}.csv",pd.concat(geo_parts).sort_values("row_position").reset_index(drop=True))
    write_table(context.tables/"final_evaluation_inner_oof.csv",pd.concat(inner_tables,ignore_index=True))
    write_json(context.manifests/"fusion_selection.json",selection)
    write_table(context.tables/"fusion_weight_trials.csv",pd.DataFrame([
        {"algorithm":s["algorithm"],"outer_fold":s["outer_fold"],"selected":r["weight"]==s["weight"],**r}
        for s in selection for r in s["weight_trials"]]))
    write_table(context.tables/"fusion_calibration.csv",pd.DataFrame([
        {"algorithm":s["algorithm"],"outer_fold":s["outer_fold"],"weight":s["weight"],"calibration":s["calibration"],
         **{f"{name}_{k}":m[k] for name,m in (("raw",s["raw_inner_metrics"]),("sigmoid",s["calibrated_inner_metrics"]))
            for k in ("roc_auc","average_precision","brier_score","balanced_accuracy","recall","precision","f1")}} for s in selection]))
    table=pd.DataFrame(rows)
    write_table(context.tables/"final_evaluation_folds.csv",table)
    keys=["roc_auc","average_precision","brier_score","balanced_accuracy","operating_balanced_accuracy","operating_recall",
        "operating_precision","operating_f1","operating_specificity"]
    ranking=table.groupby("algorithm",sort=False)[keys].mean().add_suffix("_mean").reset_index()
    ranking["label"]=ranking.algorithm.map(label_for)
    ranking["status"]="ok"
    ranking["is_baseline"]=ranking.algorithm.eq(GEO)
    ranking=ranking.sort_values(["roc_auc_mean","average_precision_mean","operating_balanced_accuracy_mean"],ascending=False).reset_index(drop=True)
    ranking.insert(0,"rank",range(1,len(ranking)+1))
    return ranking
