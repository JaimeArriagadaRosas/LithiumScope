"""Population diagnosis and expansion priorities, before any satellite acquisition."""
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree
from lithiumscope.core.scientific.evaluation.spatial_audit import EARTH_RADIUS_M

from lithiumscope.results.atomic_exports import write_table,write_json


def population_profile(manifest,quality,threshold=21.6):
    table=manifest[["latitude","longitude","Li_icpms","spatial_group"]].copy()
    table["eligible"]=quality.train_eligible.to_numpy(bool)
    table["site"]=table.latitude.round(5).astype(str)+"|"+table.longitude.round(5).astype(str)
    table["positive"]=table.Li_icpms.ge(threshold)
    table["latitude_zone"]=(np.floor(table.latitude/5)*5).astype(int)
    rows=[]
    for axis in ("spatial_group","latitude_zone"):
        for key,part in table.groupby(axis):
            eligible=part.loc[part.eligible]
            sites=eligible.groupby("site").positive.agg(["min","max"])
            rows.append({"axis":axis,"stratum":str(key),"rows":len(part),"eligible_rows":len(eligible),
                "sites":part.site.nunique(),"eligible_sites":len(sites),
                "positive_rows":int(eligible.positive.sum()),"negative_rows":int((~eligible.positive).sum()),
                "positive_sites":int((sites["min"] & sites["max"]).sum()),
                "negative_sites":int((~sites["min"] & ~sites["max"]).sum()),
                "mixed_sites":int((sites["min"]!=sites["max"]).sum())})
    return pd.DataFrame(rows)


def write_population(directory,manifest,quality,stage):
    profile=population_profile(manifest,quality)
    write_table(directory/f"population_{stage}.csv",profile)
    groups=profile.loc[profile.axis.eq("spatial_group")]
    n=int(groups.eligible_rows.sum())
    sites=int(groups.eligible_sites.sum())
    result={"rows":len(manifest),"eligible_rows":n,"eligible_sites":sites,
        "groups":len(groups),"positive_rows":int(groups.positive_rows.sum()),
        "negative_rows":int(groups.negative_rows.sum()),"mixed_sites":int(groups.mixed_sites.sum()),
        "max_group_rows":int(groups.rows.max()),"max_group_eligible_share":float(groups.eligible_rows.max()/max(1,n)),
        "max_group_site_share":float(groups.eligible_sites.max()/max(1,sites)),
        "descriptive_threshold_ppm":21.6,"scope":"population_diagnosis_not_validation_labels"}
    write_json(directory/f"population_{stage}.json",result)
    print(f"  {stage}: {n} filas QA | {sites} sitios | positivos={result['positive_rows']} | mayor grupo={result['max_group_rows']}",flush=True)
    return result


def directed_priority(ready,historical,policy,quality=None):
    """Prioritize sparsely represented groups/regions and class support using real sites."""
    required={"group","latitude","longitude","fixed_positive_21_6","nearest_historical_m",
        "source_key","source_row","source_publication"}
    if not required<=set(ready.columns):
        raise ValueError("Candidate priority missing fields: "+", ".join(sorted(required-set(ready.columns))))
    if not (ready.latitude.between(-90,90)&ready.longitude.between(-180,180)).all():
        raise ValueError("Invalid candidate coordinates")
    if quality is None:
        quality=pd.DataFrame({"train_eligible":np.ones(len(historical),bool)})
    profile=population_profile(historical,quality)
    spatial=profile.loc[profile.axis.eq("spatial_group")].set_index("stratum")
    regions=profile.loc[profile.axis.eq("latitude_zone")].set_index("stratum")
    counts=Counter(spatial.eligible_sites.to_dict())
    original=counts.copy()
    zone_counts=Counter(regions.eligible_sites.to_dict())
    classes=Counter({True:int(spatial.positive_sites.sum()),False:int(spatial.negative_sites.sum())})
    desired=float(policy.get("minority_ratio",.75))
    cap=int(policy.get("max_new_per_group",8))
    pub_cap=int(policy.get("max_new_per_publication",10))
    # The upper quartile of historical site counts defines a preventive crowding boundary.
    group_cap=max(3,int(np.ceil(spatial.eligible_sites.quantile(.75))))
    chosen_groups,chosen_publications=Counter(),Counter()
    chosen_coordinates=[]
    pending=ready.copy()
    ranked=[]
    while len(pending):
        def score(row):
            zone=str(int(np.floor(row.latitude/5)*5))
            label=bool(row.fixed_positive_21_6)
            minority=min(classes,key=classes.get)
            deficit=classes[minority]<desired*classes[not minority]
            # Group coverage first, regional coverage and class deficit second; distance breaks ties.
            return (counts[str(row.group)],int(deficit and label!=minority),zone_counts[zone],
                    -float(row.nearest_historical_m),str(row.source_key),int(row.source_row))
        ordered=sorted(pending.itertuples(),key=score)
        row=ordered[0]
        pending=pending.drop(index=row.Index)
        group=str(row.group)
        publication=str(row.source_publication)
        reason="priority_eligible"
        if original[group]>=group_cap:
            reason="already_dense_historical_group"
        elif chosen_groups[group]>=cap or counts[group]>=group_cap:
            reason="group_expansion_cap"
        elif chosen_publications[publication]>=pub_cap:
            reason="publication_expansion_cap"
        elif chosen_coordinates and BallTree(np.radians(chosen_coordinates),metric="haversine").query(
                np.radians([[row.latitude,row.longitude]]),k=1)[0][0,0]*EARTH_RADIUS_M<1000:
            reason="within_1km_of_selected_site"
        ranked.append({"index":row.Index,"historical_group_sites":int(original[group]),
            "projected_group_sites_before":int(counts[group]),"group_site_cap":group_cap,
            "priority_rank":len(ranked)+1,"priority_decision":reason})
        if reason!="priority_eligible":
            continue
        counts[group]+=1
        zone_counts[str(int(np.floor(row.latitude/5)*5))]+=1
        classes[bool(row.fixed_positive_21_6)]+=1
        chosen_groups[group]+=1
        chosen_publications[publication]+=1
        chosen_coordinates.append([float(row.latitude),float(row.longitude)])
    return pd.DataFrame(ranked,columns=["index","historical_group_sites","projected_group_sites_before",
        "group_site_cap","priority_rank","priority_decision"]).set_index("index")
