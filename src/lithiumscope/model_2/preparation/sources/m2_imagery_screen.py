"""Bounded scene and patch diagnostics through the canonical Sentinel-2 provider."""
from dataclasses import replace
import json
import math
from pathlib import Path

import pandas as pd
from lithiumscope.core.reproducibility.cache_layout import cache_entry
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.tools.acquisition.sentinel2.configuration import sentinel_config
from lithiumscope.tools.acquisition.sentinel2.provider import Sentinel2Provider

ASSETS={"red","green","blue","nir","swir16","swir22","rededge1","rededge2","rededge3","nir08","scl"}
END="2026-12-01T00:00:00Z"


def diagnostic_config(cfg):
    value=sentinel_config(cfg)
    start,end=value.datetime.split("/",1)
    if len(start)==10:
        start+="T00:00:00Z"
    if end=="..":
        end=END
    elif len(end)==10:
        end+="T23:59:59Z"
    return replace(value,datetime=f"{start}/{end}",request_timeout_seconds=20,max_retries=1)


def check_scene(lat,lon,cfg,cache,*,provider=None):
    settings=diagnostic_config(cfg)
    identity={"lat":float(lat),"lon":float(lon),"interval":settings.datetime,
        "endpoint":settings.stac_url,"collection":settings.collection,"cloud_max":settings.cloud_cover_max,
        "limit":min(settings.search_limit,20),"patch_size":settings.patch_size_m,"assets":sorted(ASSETS),
        "revision":"canonical_provider_v3"}
    path=cache_entry(cache, canonical_json_hash(identity)+".json")
    try:
        if path.is_file():
            receipt=json.loads(path.read_text(encoding="utf-8"))
            if receipt.get("identity")==identity and receipt.get("state") in ("scene_assets_available","no_scene_in_bounded_search"):
                return receipt
        provider=provider or Sentinel2Provider(settings)
        features=provider.search_candidate_scenes(lat,lon,datetime=settings.datetime,max_items=identity["limit"])
        compatible=[v for v in features if ASSETS<=set(v.get("assets",{}))]
        receipt={"identity":identity,"state":"scene_assets_available" if compatible else "no_scene_in_bounded_search",
            "scene_count":len(features),"compatible_scene_count":len(compatible),
            "scene_ids":[str(v["id"]) for v in compatible],"pilot_scenes":compatible[:2],
            "patch_quality_verified":False}
        write_json(path,receipt)
        return receipt
    except (OSError,ValueError,KeyError,TypeError,RuntimeError) as exc:
        return {"identity":identity,"state":"metadata_unavailable","reason":str(exc),"patch_quality_verified":False}


def bounded_screen(table,cfg,cache,*,limit=16,pilot_root=None,pilot_limit=8):
    columns=["source_key","source_row","latitude","longitude","state","scene_ids","patch_quality_verified","reason"]
    if table.empty:
        return pd.DataFrame(columns=columns)
    pool=table.loc[table.pilot_review_eligible].copy()
    pool["cell"]=(pool.latitude*2).apply(math.floor).astype(str)+":"+(pool.longitude*2).apply(math.floor).astype(str)
    pool=pool.sort_values(["nearest_historical_m","source_key","source_row"],ascending=[False,True,True])
    pool=pool.drop_duplicates(["source_key","cell"])
    pool=pool.assign(source_rank=pool.groupby("source_key").cumcount()).sort_values(["source_rank","source_key"])
    selected=pool.drop_duplicates("cell").head(limit)
    rows=[]
    attempts=0
    provider=Sentinel2Provider(diagnostic_config(cfg))
    for row in selected.itertuples():
        receipt=check_scene(row.latitude,row.longitude,cfg,cache,provider=provider)
        result={"source_key":row.source_key,"source_row":row.source_row,"latitude":row.latitude,"longitude":row.longitude,
            "state":receipt["state"],"scene_ids":";".join(receipt.get("scene_ids",[])),
            "patch_quality_verified":False,"reason":receipt.get("reason")}
        if pilot_root is not None and receipt.get("pilot_scenes") and attempts<pilot_limit:
            from .m2_patch_pilot import inspect_patch
            attempts+=1
            print(f"    Piloto real {attempts}/{pilot_limit}: {row.source_key}",flush=True)
            audits=[]
            for scene in receipt["pilot_scenes"]:
                audit=inspect_patch(scene,row.latitude,row.longitude,pilot_root)
                audits.append(audit)
                if audit.get("patch_qa_pass"):
                    break
            best=next((a for a in audits if a.get("patch_qa_pass")),next((a for a in audits if a.get("patch_quality_verified")),audits[-1]))
            result.update(best)
            result["pilot_scene_attempts"]=len(audits)
        rows.append(result)
        print(f"    [{len(rows)}/{len(selected)}] {row.source_key}: {result['state']} | QA={result.get('patch_qa_pass','N/D')}",flush=True)
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=columns)
