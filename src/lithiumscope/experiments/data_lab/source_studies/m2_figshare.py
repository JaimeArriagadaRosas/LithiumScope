"""Small public rock-only intake; preserve source bytes and verify repository metadata."""
from __future__ import annotations

import hashlib
import json
import io
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ARTICLE = "https://api.figshare.com/v2/articles/32181333"
DOI = "10.6084/m9.figshare.32181333"


def read_la_negra(path):
    raw = pd.read_csv(path,encoding="utf-8-sig")
    if not {"sample_id","latitude","longitude","Li"} <= set(raw) or raw.empty:
        raise ValueError("La Negra rock table schema changed")
    result=raw.rename(columns={"Li":"li_ppm","Li_flag":"li_flag"}).copy()
    result["material"]="outcrop_rock"
    result["method"]="AR-ICP-MS; aqua-regia partial digestion"
    result["publication"]=DOI
    result["surface_evidence"]="outcrop"
    return result


def _get(url,limit=1_000_000):
    with urlopen(Request(url,headers={"User-Agent":"LithiumScope-M2-EDA/1"}),timeout=15) as response:
        data=response.read(limit+1)
    if len(data)>limit:
        raise ValueError("Figshare intake exceeds declared byte limit")
    return data


def la_negra_original(directory):
    path=Path(directory)/"samples_rock.csv"
    if path.is_file():
        return path
    article=json.loads(_get(ARTICLE))
    if not str(article.get("doi","")).startswith(DOI):
        raise ValueError("Figshare DOI differs")
    items=[f for f in article.get("files",[]) if f.get("name")=="samples_rock.csv"]
    if not items:
        items=[f for f in article.get("files",[]) if str(f.get("name","")).lower().endswith(".zip")]
    if len(items)!=1:
        raise ValueError("No unambiguous rock CSV or ZIP")
    item=items[0]
    url=str(item["downloadUrl"])
    if not url.startswith("https://"):
        raise ValueError("Non-HTTPS Figshare file")
    data=_get(url,limit=30_000_000)
    expected=item.get("computed_md5") or item.get("supplied_md5")
    if expected and hashlib.md5(data,usedforsecurity=False).hexdigest()!=expected:
        raise ValueError("Figshare file checksum differs")
    path.parent.mkdir(parents=True,exist_ok=True)
    if str(item["name"]).lower().endswith(".zip"):
        archive=path.parent/"original.zip"
        if archive.exists() and archive.read_bytes()!=data:
            raise ValueError("Original Figshare archive changed")
        if not archive.exists():
            archive.write_bytes(data)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            members=[m for m in z.infolist() if Path(m.filename).name=="samples_rock.csv"]
            if len(members)!=1 or members[0].file_size>1_000_000:
                raise ValueError("Ambiguous or oversized rock member")
            data=z.read(members[0])
    temporary=path.with_suffix(".tmp")
    temporary.write_bytes(data)
    try:
        read_la_negra(temporary)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path
