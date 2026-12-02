"""Keep all evidence; screen repeated coordinates and source identities before pilot selection."""
import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree
from lithiumscope.core.scientific.evaluation.spatial_audit import EARTH_RADIUS_M


def consolidate(table):
    if table.empty:
        return table.copy(), pd.DataFrame(columns=["source_key","source_row","source_key_other","source_row_other","distance_m"])
    result=table.copy().reset_index(drop=True)
    result["site_key"]=result.latitude.round(5).astype(str)+"|"+result.longitude.round(5).astype(str)
    result["cross_source_same_site"]=False
    result["exact_site_rows"]=0
    result["exact_site_conflict"]=False
    known=result.loc[result.valid_coordinates & result.valid_li]
    for _,part in known.groupby("site_key"):
        result.loc[part.index,"exact_site_rows"]=len(part)
        result.loc[part.index,"cross_source_same_site"]=part.source_key.nunique()>1
        result.loc[part.index,"exact_site_conflict"]=part.fixed_positive_21_6.nunique()>1
    pool=result.loc[result.ordinary_pilot_candidate].copy()
    edges=[]
    if len(pool):
        coords=np.radians(pool[["latitude","longitude"]].to_numpy(float))
        neighbours,distances=BallTree(coords,metric="haversine").query_radius(coords,r=100/EARTH_RADIUS_M,return_distance=True)
        for i,(ids,ds) in enumerate(zip(neighbours,distances)):
            for j,d in zip(ids,ds):
                if j<=i or pool.iloc[i].source_key==pool.iloc[j].source_key:
                    continue
                a,b=pool.iloc[i],pool.iloc[j]
                edges.append({"source_key":a.source_key,"source_row":int(a.source_row),
                    "source_key_other":b.source_key,"source_row_other":int(b.source_row),"distance_m":float(d*EARTH_RADIUS_M)})
    result["pilot_review_eligible"]=result.ordinary_pilot_candidate & ~result.exact_site_conflict
    return result,pd.DataFrame(edges,columns=["source_key","source_row","source_key_other","source_row_other","distance_m"])
