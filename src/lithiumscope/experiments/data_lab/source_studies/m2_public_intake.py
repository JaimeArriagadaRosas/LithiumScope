"""Public source acquisition with bounded downloads and explicit schema review.

Gard v1.1 tables are separate; never interpret unknown columns or join by row position.
McGee DataCite metadata is retained even when no machine-readable download is exposed.
"""
from pathlib import Path
import hashlib
import json
from urllib.request import Request,urlopen

import pandas as pd
from lithiumscope.results.atomic_exports import write_json,write_table

GARD_RECORD="https://zenodo.org/records/3359791/files/"
GARD_FILES={"sample.csv":("2dc3b1880c626be8637828f326102eec",300_000_000),
            "trace.csv":("1458d9be1bee02b5da1aa22d915e5520",125_000_000)}
MCGEE_DOI="10.60520/IEDA/113990"
MCGEE_SUPPLEMENT="https://www.jvolcanica.org/ojs/index.php/volcanica/article/view/353/606"


def acquire(url,path,limit,md5=None):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    def checksum(file):
        digest=hashlib.md5(usedforsecurity=False)
        with file.open("rb") as handle:
            for block in iter(lambda:handle.read(1024*1024),b""):
                digest.update(block)
        return digest.hexdigest()
    if path.is_file():
        if md5 and checksum(path)!=md5:
            raise ValueError("Cached source checksum differs: "+path.name)
        return path
    temp=path.with_suffix(path.suffix+".partial")
    try:
        with urlopen(Request(url,headers={"User-Agent":"LithiumScope-M2-EDA/2"}),timeout=45) as response, temp.open("wb") as out:
            total=0
            for block in iter(lambda:response.read(1024*1024),b""):
                total+=len(block)
                if total>limit:
                    raise ValueError("Source download exceeds declared limit")
                out.write(block)
        if not total or (md5 and checksum(temp)!=md5):
            raise ValueError("Source empty or checksum differs")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    return path


def column(columns,names):
    mapping={str(c).strip().casefold():c for c in columns}
    return next((mapping[n] for n in names if n in mapping),None)


def gard_subset(sample,trace,historical):
    sh=pd.read_csv(sample,nrows=0).columns
    th=pd.read_csv(trace,nrows=0).columns
    sid=column(sh,("sample_id",))
    foreign=column(sh,("trace_id",))
    tid=column(th,("trace_id",))
    lat=column(sh,("latitude","lat"))
    lon=column(sh,("longitude","lon","long"))
    li=column(th,("li","li_ppm","li (ppm)","li(ppm)"))
    if None in (sid,foreign,tid,lat,lon,li):
        raise ValueError("Unrecognised Gard sample/trace schema: explicit join and ppm review required")
    # Gard et al. (2019), Fig. 1 / Table 1: sample.trace_id -> trace.trace_id.
    optional={k:column(sh,v) for k,v in {"material":("material",),"lithology":("rock_name","rockname","rock_type","rocktype"),
        "publication":("ref_id","reference","doi"),"method":("method","method_id"),"rock_origin":("rock_origin",),
        "depth":("depth",),"location_precision":("loc_prec",),"datum":("datum",)}.items()}
    # Expanded regional envelope is review-only; final ordinary pilot stays inside historical envelope.
    bounds=(historical.latitude.min()-3,historical.latitude.max()+3,historical.longitude.min()-3,historical.longitude.max()+3)
    parts=[]
    for chunk in pd.read_csv(sample,usecols=list(dict.fromkeys([sid,foreign,lat,lon,*[v for v in optional.values() if v is not None]])),
                             chunksize=50000,dtype={sid:str,foreign:str},low_memory=False):
        y=pd.to_numeric(chunk[lat],errors="coerce")
        x=pd.to_numeric(chunk[lon],errors="coerce")
        parts.append(chunk.loc[y.between(*bounds[:2]) & x.between(*bounds[2:])])
    sites=pd.concat(parts,ignore_index=True)
    if sites[sid].duplicated().any() or sites[sid].isna().any():
        raise ValueError("Gard sample keys not unique")
    sites=sites.loc[sites[foreign].notna()].copy()
    sites[foreign]=sites[foreign].str.strip().str.replace(r"\.0$","",regex=True)
    ids=set(sites[foreign])
    measures=[]
    for chunk in pd.read_csv(trace,usecols=[tid,li],dtype={tid:str},chunksize=100000):
        chunk[tid]=chunk[tid].str.strip().str.replace(r"\.0$","",regex=True)
        measures.append(chunk.loc[chunk[tid].isin(ids)])
    values=pd.concat(measures,ignore_index=True)
    if values[tid].duplicated().any():
        raise ValueError("Gard trace keys not unique; review replicate measurements")
    # The published trace table is in ppm; source-specific method still requires review.
    merged=sites.rename(columns={sid:"sample_id",foreign:"trace_id",lat:"latitude",lon:"longitude",**{v:k for k,v in optional.items() if v is not None}})
    merged=merged.merge(values.rename(columns={tid:"trace_id",li:"li_ppm"}),on="trace_id",validate="many_to_one")
    return merged.loc[pd.to_numeric(merged.li_ppm,errors="coerce").notna()].copy()


def acquire_public(key,directory,historical):
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    if key=="gard_whole_rock_2019":
        originals=[]
        for name,(md5,limit) in GARD_FILES.items():
            print("    Gard: verificando/adquiriendo "+name,flush=True)
            originals.append(acquire(GARD_RECORD+name+"?download=1",directory/name,limit,md5))
        write_json(directory/"schema_inventory.json",{p.name:list(pd.read_csv(p,nrows=0).columns) for p in originals})
        result=gard_subset(*originals,historical)
        output=directory/"derived_regional_review.csv"
        write_table(output,result)
        return output,result,originals
    if key!="mcgee_carran_2025":
        raise ValueError("Unregistered public source")
    meta=acquire("https://api.datacite.org/dois/"+MCGEE_DOI,directory/"datacite.json",2_000_000)
    record=json.loads(meta.read_text(encoding="utf-8"))["data"]["attributes"]
    if str(record.get("doi","")).casefold()!=MCGEE_DOI.casefold():
        raise ValueError("McGee DOI metadata mismatch")
    urls=record.get("contentUrl") or []
    if isinstance(urls,str):
        urls=[urls]
    candidates=[u for u in urls if isinstance(u,str) and u.startswith("https://") and u.split("?")[0].lower().endswith((".csv",".xlsx",".xls",".zip"))]
    # Publisher's verified supplementary spreadsheet (article DOI 10.30909/vol/kotd5867).
    # Download separately from DataCite contentUrl; do not infer column units or sample joins.
    supplement=acquire(MCGEE_SUPPLEMENT,directory/"publisher_supplement_1.xlsx",30_000_000)
    originals=[meta,supplement]
    for i,url in enumerate(candidates[:2]):
        suffix=Path(url.split("?")[0]).suffix.lower()
        originals.append(acquire(url,directory/f"original_{i}{suffix}",30_000_000))
    inventory={}
    for path in originals[1:]:
        if path.suffix==".csv":
            inventory[path.name]=list(pd.read_csv(path,nrows=0).columns)
        elif path.suffix in (".xls",".xlsx"):
            with pd.ExcelFile(path) as book:
                inventory[path.name]={sheet:book.parse(sheet,header=None,nrows=12).fillna("").astype(str).values.tolist()
                                      for sheet in book.sheet_names}
        else:
            import zipfile
            with zipfile.ZipFile(path) as archive:
                inventory[path.name]=archive.namelist()
    write_json(directory/"source_inventory.json",{"doi":MCGEE_DOI,"landing_url":record.get("url"),"files":inventory,"content_urls":urls,"publisher_supplement":MCGEE_SUPPLEMENT,
                "publisher_article_doi":"10.30909/vol/kotd5867"})
    raise FileNotFoundError("McGee original schema / linked Li and coordinates require explicit review; see source_inventory.json")
