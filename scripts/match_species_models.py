"""Match AGE fish-monitoring species to downloadable CC models on Sketchfab."""
import collections
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
FISH_CSV = DATA_DIR / "raw" / "lu-sw-bio-fish.csv"
OUT_CSV = DATA_DIR / "species_model_matches.csv"
SEARCH_URL = "https://api.sketchfab.com/v3/search"


@dataclass(frozen=True)
class SpeciesMatch:
    species: str
    site_count: int
    total_abundance: int
    model_count: int
    best_model_name: str
    best_model_author: str
    best_model_license: str
    best_model_url: str


def load_species_stats(path: Path) -> dict[str, tuple[int, int]]:
    sites: dict[str, set[str]] = collections.defaultdict(set)
    abundance: collections.Counter[str] = collections.Counter()
    with path.open(encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle, delimiter=";"):
            species = row["Espèce"].strip()
            sites[species].add(row["Location code"])
            abundance[species] += int(row["Abundance"] or 0)
    return {s: (len(sites[s]), abundance[s]) for s in sites}


def search_models(query: str) -> list[dict]:  # Sketchfab search results; schema not typed here
    params = urllib.parse.urlencode({"type": "models", "q": query, "downloadable": "true", "count": 24})
    with urllib.request.urlopen(f"{SEARCH_URL}?{params}", timeout=30) as response:
        return json.load(response)["results"]


def match_species(species: str, stats: tuple[int, int]) -> SpeciesMatch:
    genus = species.split()[0].lower()
    # Exact binomial in name/tags first; fall back to genus to flag near matches.
    models = [m for m in search_models(species) if species.lower() in (m["name"] + " " + " ".join(t["name"] for t in m["tags"])).lower().replace("-", " ")]
    if not models:
        models = [m for m in search_models(species) if genus in m["name"].lower()]
    best = max(models, key=lambda m: m.get("likeCount", 0), default=None)
    return SpeciesMatch(
        species=species,
        site_count=stats[0],
        total_abundance=stats[1],
        model_count=len(models),
        best_model_name=best["name"] if best else "",
        best_model_author=best["user"]["username"] if best else "",
        best_model_license=best["license"]["label"] if best and best.get("license") else "",
        best_model_url=f"https://sketchfab.com/3d-models/{best['uid']}" if best else "",
    )


if __name__ == "__main__":
    matches = []
    for species, stats in sorted(load_species_stats(FISH_CSV).items(), key=lambda kv: -kv[1][0]):
        matches.append(match_species(species, stats))
        time.sleep(0.3)
    with OUT_CSV.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(SpeciesMatch.__dataclass_fields__))
        writer.writeheader()
        writer.writerows(asdict(m) for m in matches)
    print(f"{len(matches)} species -> {OUT_CSV}", file=sys.stderr)
