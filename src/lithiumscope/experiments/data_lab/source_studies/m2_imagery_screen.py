"""Bounded STAC metadata checks; a scene hit does not prove patch quality."""
from __future__ import annotations

import json
from urllib.request import Request, urlopen
from pathlib import Path
import math

import pandas as pd

from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json

ASSETS = {"red","green","blue","nir","swir16","swir22","rededge1","rededge2","rededge3","nir08","scl"}


def check_scene(lat, lon, cfg, cache, *, opener=urlopen):
    imagery = cfg["imagery"]
    endpoint = imagery["stac_url"].rstrip("/")+"/search"
    half_lat=320/110540
    half_lon=320/(111320*max(.01,math.cos(math.radians(lat))))
    query = {"collections":[imagery["collection"]], "bbox":[float(lon-half_lon),float(lat-half_lat),float(lon+half_lon),float(lat+half_lat)],
             "datetime":imagery["datetime"], "limit": min(int(imagery.get("search_limit",20)),20),
             "query":{"eo:cloud_cover":{"lte":float(imagery["cloud_cover_max"])}}}
    path = Path(cache)/(canonical_json_hash({"endpoint":endpoint,"query":query,"required_assets":sorted(ASSETS),"revision":"whole_patch_bbox_v2"})+".json")
    if path.is_file():
        receipt = json.loads(path.read_text(encoding="utf-8"))
        if receipt.get("query")==query and receipt.get("endpoint")==endpoint and receipt.get("state") in ("scene_assets_available","no_scene_in_bounded_search"):
            return receipt
    try:
        request = Request(endpoint,data=json.dumps(query).encode(),headers={"Content-Type":"application/json","User-Agent":"LithiumScope-M2-EDA/1"})
        with opener(request,timeout=12) as response:
            data = json.loads(response.read(2_000_001))
        features = data["features"]
        compatible = [v for v in features if ASSETS <= set(v.get("assets",{}))]
        compatible.sort(key=lambda v:(float(v.get("properties",{}).get("eo:cloud_cover",100)),str(v.get("id",""))))
        receipt = {"query":query,"endpoint":endpoint,"state":"scene_assets_available" if compatible else "no_scene_in_bounded_search",
                   "scene_count":len(features),"compatible_scene_count":len(compatible),
                   "scene_ids":[str(v["id"]) for v in compatible],
                   "pilot_scene":compatible[0] if compatible else None,
                   "patch_quality_verified":False}
        write_json(path,receipt)
        return receipt
    except (OSError,ValueError,KeyError,TypeError) as exc:
        return {"query":query,"endpoint":endpoint,"state":"metadata_unavailable","reason":str(exc),
                "patch_quality_verified":False}


def bounded_screen(table,cfg,cache,*,limit=8,pilot_root=None,pilot_limit=2):
    if table.empty:
        return pd.DataFrame(columns=["source_key","source_row","latitude","longitude","state","scene_ids","patch_quality_verified"])
    pool=table.loc[table.potential_image_site].copy()
    pool["cell"] = (pool.latitude*2).apply(math.floor).astype(str)+":"+(pool.longitude*2).apply(math.floor).astype(str)
    pool = pool.sort_values(["nearest_historical_m","source_key","source_row"],ascending=[False,True,True])
    # Round-robin sources before filling remaining distinct cells; no selection by Li/error.
    priority={"sarchi_puna_2023":0,"la_negra_2026":1,"mcgee_carran_2025":2,"gard_whole_rock_2019":3}
    pool = pool.assign(source_rank=pool.groupby("source_key").cumcount(),
                       source_priority=pool.source_key.map(priority).fillna(4))
    pool=pool.sort_values(["source_rank","source_priority","source_key","nearest_historical_m"],ascending=[True,True,True,False])
    selected=pool.drop_duplicates("cell").head(limit)
    rows=[]
    attempted=0
    for row in selected.itertuples():
        receipt=check_scene(row.latitude,row.longitude,cfg,cache)
        result={"source_key":row.source_key,"source_row":row.source_row,"latitude":row.latitude,
                "longitude":row.longitude,"state":receipt["state"],"scene_ids":";".join(receipt.get("scene_ids",[])),
                "patch_quality_verified":False,"reason":receipt.get("reason")}
        if pilot_root is not None and receipt.get("pilot_scene") and attempted < pilot_limit:
            attempted+=1
            from .m2_patch_pilot import inspect_patch
            print(f"    Piloto real de 10 bandas + SCL {attempted}/{pilot_limit}: {row.source_key}",flush=True)
            result.update(inspect_patch(receipt["pilot_scene"],row.latitude,row.longitude,pilot_root))
        rows.append(result)
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["source_key","source_row","latitude","longitude",
        "state","scene_ids","patch_quality_verified","reason"])
