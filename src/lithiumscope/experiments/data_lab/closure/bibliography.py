"""Consolidate exact reference aliases and isolate known publication overlaps.

No fuzzy author/year merges, no network lookups, no change to the frozen folds.
Recovered links remain proposals; unknown references are not evidence of independence.
"""
import re
import unicodedata
from collections import defaultdict
import numpy as np
import pandas as pd

DOI=re.compile(r"10\.\d{4,9}/[^\s<>]+",re.I)
ID=re.compile(r"\[(\d+)\]")
UNKNOWN={"","nan","none","unknown","<na>","n/a","not available","unconfirmed"}


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC",str(value)).casefold().split())


def aliases(value, *, georoc=False):
    value=normalize(value)
    if value in UNKNOWN:
        return set()
    if georoc and re.fullmatch(r"(?:\s*\[\d+\][,; ]*)+",value):
        return {"georoc:"+i for i in ID.findall(value)}
    return {"text:"+value}|{"doi:"+d.rstrip(".,;)").lower() for d in DOI.findall(value)}


def consolidate(source, preparation, data):
    x,_,_,sources,_,_,_=data
    base=pd.read_csv(source,encoding="utf-8-sig",low_memory=False)
    raw=base.loc[x.index.astype(int)]
    side=pd.read_csv(preparation/"publication_recovery_review.csv",dtype={"base_position":str})
    links=pd.read_csv(preparation/"recovery_identity_links.csv",dtype={"base_position":str})
    good=links.loc[links.unique_link.eq(True)&links.target_used.eq(False)]
    if (side.base_position.duplicated().any() or not side.target_used.eq(False).all()
            or not set(side.base_position)<=set(good.base_position)):
        raise ValueError("Unverified publication proposal identity")
    mapping=defaultdict(set)
    for row in side.itertuples(index=False):
        ids=ID.findall(str(row.publication_ids))
        texts=str(row.references).split(" | ")
        if len(ids)!=len(texts) or not ids:
            raise ValueError("Bibliography ID/reference alignment differs")
        for key,value in zip(ids,texts,strict=True):
            mapping["georoc:"+key].add(normalize(value))
    # Ambiguous numeric IDs remain marked, rather than being merged across conflicting texts.
    conflicts={k for k,v in mapping.items() if len(v)!=1}
    graph=defaultdict(set)
    for key,values in mapping.items():
        if key in conflicts:
            continue
        for value in values:
            for alias in aliases(value):
                graph[key].add(alias)
                graph[alias].add(key)
    def expand(keys):
        pending=list(keys)
        seen=set(keys)
        while pending:
            for item in graph[pending.pop()]-seen:
                seen.add(item)
                pending.append(item)
        return seen
    side=side.set_index("base_position")
    refs,records=[],[]
    for j,(idx,row) in enumerate(raw.iterrows()):
        row_id=str(idx)
        keys=set()
        is_georoc=normalize(sources.iloc[j])=="georoc"
        for c in ("source_publication","Geochemistry Reference"):
            if c in raw:
                keys |= aliases(row[c],georoc=is_georoc)
        recovered=row_id in side.index
        if recovered:
            proposal=side.loc[row_id]
            ids=aliases(proposal.publication_ids,georoc=True)
            keys |= ids
            for value in str(proposal.references).split(" | "):
                keys |= aliases(value)
        ambiguous=bool(keys&conflicts)
        # Keep conflicting IDs as conservative overlap signals, but never certify them.
        keys=expand(keys)
        refs.append(keys)
        records.append({"row_id":row_id,"source":str(sources.iloc[j]),"recovered_proposal":recovered,
                        "ambiguous_reference_id":ambiguous,"reference_available":bool(keys),
                        "aliases":" | ".join(sorted(keys)),"independence_certified":False})
    all_aliases=set().union(*refs)
    catalog=pd.DataFrame([{"publication_id":k,"normalized_reference":v,
                          "ambiguous_id":k in conflicts,"identity_certified":False,
                          "origin":"recovered_proposal"}
                         for k,values in sorted(mapping.items()) for v in sorted(values)] +
                        [{"publication_id":k,"normalized_reference":k.split(":",1)[1],
                          "ambiguous_id":False,"identity_certified":False,
                          "origin":"canonical_or_recovered_alias"}
                         for k in sorted(all_aliases) if k not in mapping])
    return refs,pd.DataFrame(records),catalog


def sensitivity_plan(refs,data,plan):
    """Purging uses publication metadata only; TEST labels never determine feasibility."""
    x,y,groups,sources,_,_,_=data
    rows,membership,viable=[],[],{}
    for fold,(train,test,_) in enumerate(plan,1):
        held=set().union(*(refs[j] for j in test))
        fit=np.array([j for j in train if not refs[j]&held],dtype=int)
        fit_set=set(fit)
        if set(groups.iloc[fit])&set(groups.iloc[test]):
            raise ValueError("Spatial overlap after publication purge")
        n_groups=int(groups.iloc[fit].nunique())
        before_sources=sources.iloc[train].value_counts().to_dict()
        after_sources=sources.iloc[fit].value_counts().to_dict()
        tail=int(y.iloc[fit].gt(40).sum())
        # Fixed conservative feasibility thresholds, applied before any fit.
        ok=len(fit)>=max(500,.25*len(train)) and n_groups>=30 and tail>=20
        rows.append({"outer_fold":fold,"original_train":len(train),"retained_train":len(fit),
                     "removed_known_overlap":len(train)-len(fit),"train_groups":n_groups,
                     "train_tail_gt40":tail,"original_source_counts":str(before_sources),
                     "retained_source_counts":str(after_sources),"train_unknown_reference":sum(not refs[j] for j in fit),
                     "test_rows":len(test),"test_unknown_reference":sum(not refs[j] for j in test),
                     "viable":bool(ok),"independence_certified":False,
                     "reason":"ready" if ok else "insufficient_train_rows_groups_or_tail"})
        for j in train:
            membership.append({"outer_fold":fold,"row_id":str(x.index[j]),"retained":int(j) in fit_set,
                               "reference_available":bool(refs[j]),"known_overlap":bool(refs[j]&held)})
        if ok:
            viable[fold]=(fit,test)
    return viable,pd.DataFrame(rows),pd.DataFrame(membership)
