"""Candidate provenance and geographically conservative independent site selection."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.hashing import file_sha256
from lithiumscope.core.scientific.spatial_audit import EARTH_RADIUS_M
from lithiumscope.model_2.data.source_screening import decimal_places
from lithiumscope.model_2.data.sample_source import _spatial_group
from .evidence import workspace_path,relative


def original_rows(inventory,table):
    """Resolve exact source partitions by hash, preserving reported Li/locations."""
    from tempfile import TemporaryDirectory
    from lithiumscope.datasets.adapters.georoc.research_view import normalize_research_export
    from lithiumscope.results.eda_artifacts import verify_eda
    rec=json.loads((inventory/"manifest.json").read_text(encoding="utf-8"))
    profiles={r["source"]:r for r in rec["source_inventory"] if r.get("source_path")}
    available={}
    for key in ("georoc_andean_202609","georoc_felsic_rocks"):
        if key not in profiles:
            continue
        path=workspace_path(profiles[key]["source_path"]).parent/"raw_source_identity.json"
        if not path.is_file():
            continue
        profile_dir=path.parent.parent
        profile_manifest=json.loads((profile_dir/"manifest.json").read_text(encoding="utf-8"))
        if not verify_eda(profile_dir,profile_manifest["signature"]):
            raise ValueError("GEOROC parent profile failed integrity")
        for name,digest in json.loads(path.read_text(encoding="utf-8"))["sha256"].items():
            matches=[p for p in (PROJECT_ROOT/"data").rglob(name) if p.is_file() and file_sha256(p)==digest]
            if matches:
                available[(key,name)]=(matches[0],digest)
    cache={}
    upstream={}
    rows=[]
    for row in table.itertuples():
        key=(row.source_key,str(row.source_file))
        result={"source_key":row.source_key,"source_row":int(row.source_row),"source_unique_id":str(row.source_unique_id),
            "original_verified":False,"provisional_development_eligible":False,"reason":"unresolved_original_partition"}
        if key not in available:
            rows.append(result)
            continue
        path,digest=available[key]
        try:
            if key not in cache:
                with TemporaryDirectory() as temporary:
                    normalized=Path(temporary)/path.name
                    normalize_research_export(path,normalized)
                    columns={"UNIQUE_ID","UNIQUE ID","LI(PPM)","LI (PPM)","LI_PPM","LATITUDE MIN",
                        "LATITUDE","LATITUDE MIN.","LONGITUDE MIN","LONGITUDE","LONGITUDE MIN.",
                        "LATITUDE MAX","LATITUDE MAX.","LONGITUDE MAX","LONGITUDE MAX.","CITATIONS",
                        "REFERENCE","PUBLICATION","LOCATION COMMENT","LOCATION","ROCK NAME","ROCK TYPE",
                        "DRILL DEPTH MIN","DRILL DEPTH MAX","ALTERATION"}
                    data=pd.read_csv(normalized,dtype=str,usecols=lambda c:c.strip().upper() in columns,low_memory=False)
                data.columns=[c.strip().upper() for c in data.columns]
                id_col=next(c for c in data if c in ("UNIQUE_ID","UNIQUE ID"))
                data["_id"]=data[id_col].str.strip().str.replace(r"\.0$","",regex=True)
                cache[key]=data
                upstream[relative(path)]=digest
                if file_sha256(path)!=digest:
                    raise ValueError("GEOROC original changed during normalization")
            data=cache[key]
            ident=re.sub(r"\.0$","",str(row.source_unique_id))
            matched=data.loc[data._id.eq(ident)]
            if len(matched)!=1:
                raise ValueError("original ID ambiguous")
            raw=matched.iloc[0]
            def val(*names):
                return next((str(raw[n]).strip() for n in names if n in raw and pd.notna(raw[n])),"")
            li=float(val("LI(PPM)","LI (PPM)","LI_PPM"))
            lat=val("LATITUDE MIN","LATITUDE","LATITUDE MIN.")
            lon=val("LONGITUDE MIN","LONGITUDE","LONGITUDE MIN.")
            latmax=val("LATITUDE MAX","LATITUDE MAX.") or lat
            lonmax=val("LONGITUDE MAX","LONGITUDE MAX.") or lon
            if not np.isclose(li,row.li_ppm,atol=1e-7,rtol=0) or not np.isclose(float(lat),row.latitude,atol=1e-5,rtol=0) or not np.isclose(float(lon),row.longitude,atol=1e-5,rtol=0):
                raise ValueError("original Li/coordinate mismatch")
            result["original_verified"]=True
            result["source_publication"]=val("CITATIONS","REFERENCE","PUBLICATION")
            result["location_comment"]=val("LOCATION COMMENT")
            result["reported_decimal_places"]=min(decimal_places(lat),decimal_places(lon))
            result["coordinate_extent_m"]=float(np.hypot((float(latmax)-float(lat))*111320,
                (float(lonmax)-float(lon))*111320*np.cos(np.radians(float(lat)))))
            text=" ".join(val(n) for n in ("LOCATION COMMENT","LOCATION","ROCK NAME","ROCK TYPE","DRILL DEPTH MIN","DRILL DEPTH MAX","ALTERATION"))
            depth=[pd.to_numeric(val(n),errors="coerce") for n in ("DRILL DEPTH MIN","DRILL DEPTH MAX")]
            method=str(row.method)
            unsafe=bool(re.search(r"drill|borehole|underground|subsurface|xenolith|enclave|mine tailing|metaborate|tetraborate|aqua.regia",text+" "+method,re.I)) or any(pd.notna(v) and v>0 for v in depth)
            result["analytical_method_reported"]=method
            # Decimal precision and coordinate extent are not actual field/GPS accuracy.
            result["field_accuracy_certified"]=False
            result["field_surface_certified"]=False
            result["analytical_method_certified"]=False
            eligible=(str(row.material).upper()=="WHOLE ROCK" and str(row.tectonic_setting).upper()=="CONVERGENT MARGIN"
                and bool(re.search(r"\[\d+\]",result["source_publication"])) and result["reported_decimal_places"]>=3
                and result["coordinate_extent_m"]<=100 and not unsafe)
            result["provisional_development_eligible"]=bool(eligible)
            result["reason"]="provisional_original_whole_rock" if eligible else "domain_coordinate_or_subsurface_review"
        except (OSError,ValueError,KeyError,TypeError,StopIteration) as exc:
            result["reason"]=str(exc)
        rows.append(result)
    return pd.DataFrame(rows),upstream


def select_sites(table,review,historical,cfg,quality=None):
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    pool=table.loc[table.pilot_review_eligible].copy().reset_index(drop=True)
    if pool.empty:
        return pool
    xy=np.radians(pool[["latitude","longitude"]].to_numpy(float))
    links=BallTree(xy,metric="haversine").query_radius(xy,r=100/EARTH_RADIUS_M)
    indices=np.concatenate(links)
    indptr=np.r_[0,np.cumsum([len(x) for x in links])]
    _,labels=connected_components(csr_matrix((np.ones(len(indices)),indices,indptr),shape=(len(pool),len(pool))),directed=False)
    pool["cluster"]=labels
    mixed=pool.groupby("cluster").fixed_positive_21_6.nunique()
    pool["cluster_conflict"]=pool.cluster.isin(mixed[mixed>1].index)
    pool=pool.merge(review,on=["source_key","source_row","source_unique_id"],how="left",validate="one_to_one")
    pool["selected"]=False
    pool["decision"]="provenance_or_cluster_review"
    ready=pool.loc[~pool.cluster_conflict & pool.provisional_development_eligible.eq(True)].copy()
    ready["group"]=[_spatial_group(y,x,float(cfg["training"]["spatial_group_degrees"])) for y,x in zip(ready.latitude,ready.longitude)]
    # Anchor existing historical groups; never introduce new sites into a different
    # group less than 1 km from each other (potential cross-fold overlap).
    ready=ready.sort_values(["nearest_historical_m","source_key","source_row"],ascending=[False,True,True])
    ready=ready.drop_duplicates("cluster").drop_duplicates("source_unique_id")
    from .balance import directed_priority
    priority=directed_priority(ready,historical,cfg["training"]["targeted_preparation"],quality)
    pool=pool.join(priority)
    for idx,row in priority.iterrows():
        if row.priority_decision!="priority_eligible":
            pool.loc[idx,"decision"]=row.priority_decision
    ready=ready.join(priority)
    ready=ready.loc[ready.priority_decision.eq("priority_eligible")].sort_values("priority_rank")
    chosen=[]
    limit=int(cfg["training"]["targeted_preparation"]["max_new_sites"])
    for idx,row in ready.iterrows():
        if len(chosen)>=limit:
            pool.loc[idx,"decision"]="bounded_budget"
            continue
        if chosen:
            prev=pool.loc[chosen]
            dist=BallTree(np.radians(prev[["latitude","longitude"]]),metric="haversine").query(
                np.radians([[row.latitude,row.longitude]]),k=1)[0][0,0]*EARTH_RADIUS_M
            if dist<1000:
                pool.loc[idx,"decision"]="within_1km_of_selected_site"
                continue
        chosen.append(idx)
        pool.loc[idx,"selected"]=True
        pool.loc[idx,"decision"]="selected_for_real_patch_QA"
    return pool
