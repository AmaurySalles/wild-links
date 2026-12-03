"""Fetch Sketchfab model metadata (MNHNL catalogue + freshwater taxa search) to CSV."""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, asdict
from pathlib import Path

API_ROOT = "https://api.sketchfab.com/v3"
MNHNL_USERNAME = "mnhnl"
FRESHWATER_QUERIES: tuple[str, ...] = (
    "Margaritifera", "pearl mussel", "Unio crassus", "freshwater mussel",
    "Salmo trutta", "brown trout", "Cottus gobio", "bullhead fish",
    "Astacus astacus", "noble crayfish", "signal crayfish", "Lutra lutra",
    "otter", "mayfly", "Ephemeroptera", "caddisfly", "stonefly", "dragonfly larva",
    "Esox lucius", "pike fish", "barbel", "grayling Thymallus", "Atlantic salmon",
    "European eel", "beaver Castor fiber", "kingfisher", "dipper Cinclus",
    "water crowfoot Ranunculus", "macrophyte", "aquatic plant",
)
OUT_DIR = Path(__file__).resolve().parent.parent / "data"


@dataclass(frozen=True)
class ModelRecord:
    uid: str
    name: str
    author: str
    license: str
    is_downloadable: bool
    face_count: int
    tags: str
    categories: str
    url: str
    query: str


def get_json(url: str) -> dict:  # Sketchfab JSON payload; schema not typed here
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def iter_pages(url: str):
    while url:
        page = get_json(url)
        yield from page["results"]
        url = page.get("next")
        time.sleep(0.3)


def to_record(model: dict, query: str) -> ModelRecord:
    license_info = model.get("license") or {}
    return ModelRecord(
        uid=model["uid"],
        name=model["name"],
        author=model["user"]["username"],
        license=license_info.get("label", "") if isinstance(license_info, dict) else str(license_info),
        is_downloadable=bool(model.get("isDownloadable")),
        face_count=int(model.get("faceCount") or 0),
        tags=";".join(t["name"] for t in model.get("tags", [])),
        categories=";".join(c["name"] for c in model.get("categories", [])),
        url=f"https://sketchfab.com/3d-models/{model['uid']}",
        query=query,
    )


def write_csv(records: list[ModelRecord], path: Path) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(ModelRecord.__dataclass_fields__))
        writer.writeheader()
        writer.writerows(asdict(r) for r in records)
    print(f"{len(records)} rows -> {path}", file=sys.stderr)


def fetch_mnhnl() -> list[ModelRecord]:
    url = f"{API_ROOT}/models?user={MNHNL_USERNAME}&count=24"
    return [to_record(m, "user:mnhnl") for m in iter_pages(url)]


def fetch_freshwater(max_per_query: int = 24) -> list[ModelRecord]:
    records: dict[str, ModelRecord] = {}
    for query in FRESHWATER_QUERIES:
        params = urllib.parse.urlencode({"type": "models", "q": query, "downloadable": "true", "count": max_per_query})
        for model in get_json(f"{API_ROOT}/search?{params}")["results"]:
            records.setdefault(model["uid"], to_record(model, query))
        time.sleep(0.3)
    return list(records.values())


if __name__ == "__main__":
    OUT_DIR.mkdir(exist_ok=True)
    write_csv(fetch_mnhnl(), OUT_DIR / "sketchfab_mnhnl_models.csv")
    write_csv(fetch_freshwater(), OUT_DIR / "sketchfab_freshwater_candidates.csv")
