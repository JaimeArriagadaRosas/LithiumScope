"""Build an identity-bound, JSON-only scientific annex for any selected candidate pair."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from lithiumscope.results.organization.run_paths import eda_run
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.organization.layout import experiment_result_root
from lithiumscope.results.eda_artifacts import verify_eda


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _rows(path,columns):
    frame=pd.read_csv(path)
    return json.loads(frame[[c for c in columns if c in frame]].to_json(orient="records"))


def _selected(group,identity,root):
    run_id=identity.get("run_id","")
    result={"run_id":run_id,"algorithm":identity.get("algorithm"),
            "dataset_sha256":identity.get("dataset_sha256"),"model_sha256":identity.get("model_sha256"),
            "metrics":identity.get("training_metrics",{}),"status":identity.get("candidate_status"),
            "state":"metadata_only"}
    if not run_id or Path(run_id).name!=run_id or any(c in run_id for c in ("/",chr(92),":","..")):
        return result
    directory=root/"results"/group/"runs"/run_id
    try:
        run=read(directory/"run.json")
        if run["state"]!="completed" or not result["dataset_sha256"] or run["summary"]["dataset_sha256"]!=result["dataset_sha256"]:
            raise ValueError("Training source identity mismatch")
        ranking=directory/"tables"/"competition_ranking.csv"
        result["ranking"]=_rows(ranking,("algorithm","label","status","rmse_mean","mae_mean","r2_mean",
                "roc_auc_mean","average_precision_mean","brier_score_mean","balanced_accuracy_mean"))
        result["ranking_sha256"]=file_sha256(ranking)
        result["state"]="training_tables_available"
    except (OSError,ValueError,KeyError,TypeError,pd.errors.ParserError) as exc:
        result["training_tables_reason"]=str(exc)
        return result
    try:
        link=read(directory/"manifests"/"eda_evidence.json")
        name=link["eda_run_id"]
        if Path(name).name!=name:
            raise ValueError("Invalid EDA link")
        evidence=eda_run(root/"results", group, name)
        manifest=read(evidence/"manifest.json")
        if (file_sha256(evidence/"manifest.json")!=link["manifest_sha256"]
                or manifest["source_sha256"]!=result["dataset_sha256"]
                or manifest["development_protocol"]!=link["development_protocol"]
                or not verify_eda(evidence,link["signature"])):
            raise ValueError("Training EDA link not verified")
        result["eda"]={"run_id":name,"rows_raw":manifest["rows_raw"],"rows_prepared":manifest["rows_prepared"],
                       "features":manifest["features"],"manifest_sha256":link["manifest_sha256"],
                       "source_sha256":manifest["source_sha256"],"fold_protocol":manifest["development_protocol"],
                       "figures":{k:v for k,v in manifest["artifacts"].items() if k.startswith("figures/") and k.endswith(".png")},
                       "cohort_summary":_rows(evidence/"tables"/"cohort_summary.csv",("source","stage","rows","target_min","target_median","target_max"))}
    except (OSError,ValueError,KeyError,TypeError,pd.errors.ParserError) as exc:
        result["eda_reason"]=str(exc)
    for filename in ("winner_treatment.json","winner_spectral_treatment.json"):
        path=directory/"manifests"/filename
        if not path.is_file():
            path=directory/"tables"/filename
        if path.is_file():
            try:
                result["winner_treatment"]={"file":filename,"sha256":file_sha256(path),"data":read(path)}
            except (ValueError,OSError):
                pass
    return result


def _paired(group,selected,root):
    folder=root/"results"/group
    candidates=list((folder/"experiments/robustness").glob("sim_*/paired_oof/comparison.json"))
    candidates+=list((folder/"validation/version_comparisons").glob("*/comparison.json"))
    for path in sorted(candidates,reverse=True):
        try:
            data=read(path)
            identity=data["candidate"]
            if (identity["run_id"]==selected["run_id"] and selected.get("model_sha256")
                    and identity["sha256"]==selected["model_sha256"]):
                state = ("reconstructed_development_only" if data.get("scope") ==
                         "reconstructed_release_protocol_not_published_artifact" else "paired_development_only")
                return {"state":state,"sha256":file_sha256(path),"data":data}
        except (OSError,KeyError,ValueError,TypeError):
            continue
    return {"state":"unavailable","reason":"No matching saved OOF comparison for these model bytes"}


def _targeted(selected,root,campaign="model_1_targeted"):
    folder=experiment_result_root(root/"results", campaign)
    for path in sorted(folder.glob("*/manifest.json"),reverse=True):
        try:
            data=read(path)
            if (data["state"]!="complete" or data["reference_run"]!=selected["run_id"]
                    or data["source_sha256"]!=selected["dataset_sha256"]):
                continue
            summary=data["summary"]
            return {"run_id":path.parent.name,"manifest_sha256":file_sha256(path),
                    "configurations":data["configurations"],"attempted_evaluations":data["attempted_evaluations"],
                    "calibration_fits":data["calibration_fits"],"extra_regime_fits":data.get("extra_regime_fits",0),
                    "summary":[r for r in summary if r["policy"] in {"control","selected_inner"}],
                    "scope":"exploratory_fixed_archived_folds","models_saved":False}
        except (OSError,ValueError,TypeError,KeyError):
            continue
    return None


def _research(selected,root):
    found=[]
    for source in sorted((root/"results"/"model_1"/"experiments/data_sources/profiles").glob("*")):
        if not source.is_dir():
            continue
        for path in sorted(source.glob("eda_*/manifest.json"),reverse=True):
            try:
                data=read(path)
                if (data["base_sha256"]!=selected["dataset_sha256"]
                        or not verify_eda(path.parent,data["signature"])):
                    continue
                found.append({"source":data["source_key"],"run_id":path.parent.name,
                    "doi":data["doi"],"summary":data["summary"],"eligibility":data["eligibility"],
                    "manifest_sha256":file_sha256(path),
                    "figures":{k:v for k,v in data["artifacts"].items() if k.startswith("figures/") and k.endswith(".png")}})
                break
            except (OSError,ValueError,TypeError,KeyError):
                continue
    return found


def _academic(selected,root):
    """Use a completed pilot only when its source matches the selected M1 dataset."""
    for path in sorted((root/"results/model_1/experiments/benchmarks/oasis").glob("*/manifest.json"),reverse=True):
        try:
            data=read(path)
            if data["state"]!="complete" or data["source_sha256"]!=selected["dataset_sha256"]:
                continue
            prediction=pd.read_csv(path.parent/"predictions.csv")
            if (len(prediction)!=data["rows"] or prediction.row_id.duplicated().any()
                    or prediction.fold.nunique()!=5):
                continue
            from sklearn.metrics import mean_squared_error, r2_score
            import numpy as np
            scores=[(float(np.sqrt(mean_squared_error(p.truth,p.prediction))),
                     float(r2_score(p.truth,p.prediction))) for _,p in prediction.groupby("fold")]
            rmse,r2=np.asarray(scores).mean(axis=0)
            if not np.allclose([rmse,r2],[data["summary"]["rmse_mean"],data["summary"]["r2_mean"]],atol=1e-8,rtol=0):
                continue
            return {"run_id":path.parent.name,"rows":data["rows"],"trials_per_outer_fold":data["trials_per_outer_fold"],
                    "rmse_mean":float(rmse),"r2_mean":float(r2),"domain":data["domain"],
                    "manifest_sha256":file_sha256(path),"predictions_sha256":file_sha256(path.parent/"predictions.csv"),
                    "scope":"own_truncated_cohort_random_cv"}
        except (OSError,ValueError,KeyError,TypeError):
            continue
    return None


def _m2_diagnostics(selected,root):
    """Snapshot only diagnostics bound to the selected model and dataset."""
    if not all(selected.get(k) for k in ("run_id","model_sha256","dataset_sha256")):
        return {"state":"unavailable"}
    folder=root/"results/model_2/validation/version_comparisons"
    for path in sorted(folder.glob("*/recovered_reports/recovery_status.json"),reverse=True):
        try:
            status=read(path)
            if (status.get("run_id")!=selected["run_id"]
                    or status.get("model_sha256")!=selected["model_sha256"]
                    or status.get("dataset_sha256")!=selected["dataset_sha256"]
                    or status.get("training") is not False):
                continue
            item=status["reports"]["scientific_diagnostics"]
            summary_path=path.with_name("scientific_diagnostics_summary.json")
            summary=read(summary_path)
            if (item["state"]!="complete" or summary.get("state")!="complete"
                    or summary!=item["result"] or summary.get("samples") not in (706,783)
                    or summary.get("no_field_rock_certifications") is not True
                    or summary.get("not_independent_external_validation") is not True):
                continue
            return {"state":"complete","comparison_run":path.parents[1].name,
                    "status_sha256":file_sha256(path),"summary_sha256":file_sha256(summary_path),
                    "data":summary}
        except (OSError,ValueError,KeyError,TypeError):
            continue
    return {"state":"unavailable","reason":"No matching completed historical M2 diagnostics"}


def gather_current(m1,m2,*,root):
    selected={group:_selected(group,ident,root) for group,ident in (("model_1",m1),("model_2",m2))}
    from lithiumscope.model_1.methodology.reference_benchmarks import OASIS_M1
    return {"state":"CURRENT_SELECTION_EVIDENCE","models":selected,"oasis_m1":OASIS_M1,
            "paired":{g:_paired(g,s,root) for g,s in selected.items()},
            "m1_targeted":_targeted(selected["model_1"],root),
            "m1_balanced":_targeted(selected["model_1"],root,"model_1_balanced"),
            "research_sources":_research(selected["model_1"],root),
            "m1_academic":_academic(selected["model_1"],root),
            "m2_diagnostics":_m2_diagnostics(selected["model_2"],root),
            "independent_holdout":False,"user_release_approval_required":True}
