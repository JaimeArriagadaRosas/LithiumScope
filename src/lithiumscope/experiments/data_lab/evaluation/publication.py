"""Publication overlap is descriptive, never a predictor or partition selector."""
import pandas as pd

from lithiumscope.experiments.model_1.data_expansion.sensitivity_data import historical_tokens,tokens


def audit(source, directory, data, plan):
    x,_,_,_,_,_,_=data
    base=pd.read_csv(source,low_memory=False,encoding="utf-8-sig")
    refs=historical_tokens(base.loc[x.index.astype(int)])
    side=pd.read_csv(directory/"publication_recovery_review.csv",dtype={"base_position":str})
    if side.base_position.duplicated().any() or side.target_used.any():
        raise ValueError("Publication sidecar identity invalid")
    lookup=side.set_index("base_position")
    recovered=[]
    for i,row_id in enumerate(x.index.astype(str)):
        if row_id in lookup.index:
            row=lookup.loc[row_id]
            refs[i] |= tokens(row.publication_ids)
            for reference in str(row.references).split(" | "):
                refs[i] |= tokens(reference)
            recovered.append(True)
        else:
            recovered.append(False)
    records=[]
    for fold,(train,test,inner) in enumerate(plan,1):
        for i,(fit,held) in enumerate([(train,test),*inner]):
            train_refs=set().union(*(refs[j] for j in fit))
            for j in held:
                records.append({"outer_fold":fold,"inner_fold":i,"row_id":str(x.index[j]),
                    "reference_available":bool(refs[j]),"reference_recovered":recovered[j],
                    "known_overlap_with_train":bool(refs[j]&train_refs),"independence_certified":False})
    return pd.DataFrame(records)
