# Pipeline skeleton: plan

Wayfinder ticket: [Pipeline skeleton](https://github.com/AmaurySalles/wild-links/issues/8). Glossary and rules: [`CONTEXT.md`](../../CONTEXT.md).

This was a plan for the team to build; it is now **built** in `pipeline/` (see README). It defines the **fetch** layer: one script per source, saving raw snapshots that later steps read. It does not cover choosing animals, writing quiz questions or generating `trail-stops-v2.geojson`. Those have their own tickets.

## Where it fits

```mermaid
flowchart LR
  F["fetch (this plan)<br/>raw snapshots"] --> E["Biome evidence sheet"]
  E --> P["Choose ~5 animals per Habitat<br/>(by hand)"]
  F --> G
  P --> G["Card generator"]
  Q["Quiz design"] --> G
  G --> K["AI drafts kid text<br/>team approves"]
  K --> V["trail-stops-v2.geojson"]
```

## Decisions

| # | Decision |
|---|---|
| 1 | Python 3.12+, in a project virtual environment. Dependencies: `requests`, `geopandas`, `shapely`. |
| 2 | GBIF through the public search API (no account). The download API's DOI isn't worth the account and wait tonight. |
| 3 | One folder per source under `data/sources/<source>/`, each with a `manifest.json`. Files under 5 MB are committed so teammates can work offline. Larger files are git-ignored and re-fetched with one command. |
| 4 | No personal data: drop `recordedBy`, `identifiedBy` and observer user names. Photo credits keep the name the licence requires. |
| 5 | Snapshots are raw: no filtering beyond the query itself. Interpretation happens in later steps. |
| 6 | When sources disagree, raw files win (see `CONTEXT.md`). |

## Layout

```
pipeline/
  __init__.py
  __main__.py        # CLI: python -m pipeline fetch [--source gbif --source age_bio ...]
  config.py          # paths, city box, years, habitats file, User-Agent
  http.py            # session with retries + backoff on 429/5xx, per-host rate limits
  snapshot.py        # write files + manifest.json (sha256, rows, fetched_at, url, licence)
  errors.py          # SourceFetchError(source, url, status), SnapshotError
  sources/
    gbif_occurrences.py
    inaturalist.py
    age_bio.py
    age_layers.py
    anf_biotopes.py
    mnhnl_checklists.py
    eu_annexes.py
    invasives.py
    land_cover.py
    names.py
requirements.txt
data/sources/<source>/...
```

Conventions follow the repo's coding rules: type hints everywhere, a `Source` enum and dataclasses rather than raw dicts, custom exceptions with structured fields, no swallowed errors.

**Shared config:**
- City box: lat 49.57–49.65, lon 6.07–6.19, the same as `docs/trail/trail-plan.md`.
- Years: 2015–2026.
- Habitats: `data/trail/trail-stops-v1.geojson`.

## Sources

| Source | What | Endpoint and parameters | Output | Size, git | Licence |
|---|---|---|---|---|---|
| `gbif_occurrences` | Animal records in the city box | `api.gbif.org/v1/occurrence/search?geometry=<box WKT>&kingdomKey=1&year=2015,2026&hasCoordinate=true`. Pages of 300 records, roughly 55k records in about 190 requests. Keep: key, datasetKey, speciesKey, scientificName, class, order, family, lat, lon, coordinateUncertaintyInMeters, eventDate, year, month, basisOfRecord, individualCount, license. | `occurrences.csv.gz` | ~3 MB, committed | Per record (CC0 / CC BY / CC BY-NC) |
| `inaturalist` | Species counts in the box; Luxembourg month histograms and photos for chosen species | `api.inaturalist.org/v1/observations/species_counts` with box. Then per chosen species: `observations/histogram?place_id=8147&interval=month_of_year`, and observations with `photo_license=cc0,cc-by,cc-by-sa,cc-by-nc,…`. Keep licence and credit on every photo; the frontend decides which to show. At most 60 requests a minute. | `species_counts.json`, `histograms/<taxon>.json`, `photos/<taxon>.json` | small, committed | Per photo |
| `age_bio` | AGE LU-SW-BIO raw monitoring: fish, macroinvertebrates, macrophytes, diatoms | data.public.lu dataset `raw-monitoring-data-for-biological-quality-elements-in-luxembourg-rivers-and-streams`. Resolve the latest resource URLs through `data.public.lu/api/1/datasets/<slug>/`, not hard-coded links. | 4 CSVs | ~10 MB, git-ignored (fish CSV is already in `data/raw/`) | CC0 |
| `age_layers` | Water bodies, 2021 status, corridors, restoration, weirs, floods | data.public.lu slugs from the [stop-card research](https://github.com/AmaurySalles/wild-links/blob/research/stop-card-sources/docs/research/stop-card-sources.md): `masses-deau-de-surface-2021-cours-deau`, `letat-ecologique-des-masses-deaux-de-surface-2021`, `potentiel-ecologique-2021`, `eq-biologiques-bio-appreciation-globale-2021`, `bio-poissons-2021`, `concept-of-aquatic-habitat-connectivity`, `cartographie-des-ouvrages-transversaux-2021`, `cartographie-du-milieu-physique-2021-evaluation-en-5-classes`, `remeandrage-et-restauration-du-lit-du-cours-deau`, `introduction-delements-structurels-dans-le-lit-du-cours-deau`, `retablissement-et-protection-de-conditions-hydrologiques-proche-de-letat-naturel`, `flood-hazard-maps-100-year-flood`, `floodplain-1995-flood-event-alzette`. Prefer GeoJSON, else GPKG. Clip to the city box before saving. | one GeoJSON each, clipped | small once clipped, committed | CC0 |
| `anf_biotopes` | Biotope cadastre (open landscape + forest), public forests, remarkable trees, quiet areas | slugs `cadastre-des-biotopes-du-milieu-ouvert`, `cadastre-des-biotopes-du-milieu-forestier`, `forets-publiques`, `arbres-remarquables`, `environmental-noise-potential-quiet-areas` | raw zips git-ignored; clipped GeoJSON committed | zips ~100 MB | CC0 |
| `mnhnl_checklists` | LU red lists and the bird-name checklist | GBIF `species/search?datasetKey=<key>&limit=1000`, then `/species/{key}/distributions` for `threatStatus`. Keys: breeding birds `3e1c76e4-34c5-4c63-bb75-0b686ec0de09`, Odonata `3b66b40e-16bc-41e7-a12a-73eeec006720`, Orthoptera `5e59b985-2924-496d-a509-f0e29982dfad`, Amphibia `ee21b5af-548b-4bb3-b715-de602a2f2b8c`, bats `63b44d28-d6d1-4993-be93-8ba1c98476d1`, reptiles `c2022eff-bb19-43d2-addd-10658b3d95fd`, bird names `90c3329b-7e4e-4694-bdea-23402de47459` | one JSON per checklist | small, committed | CC0 |
| `eu_annexes` | Habitats Directive II/IV, Birds Directive I | ChecklistBank `api.checklistbank.org/dataset/{314298,314304,314945}/nameusage/search?limit=1000&offset=N` | one JSON each | small, committed | CC0 |
| `land_cover` | Official land cover over the city box; defines Biomes (grouping in [land-cover research](https://github.com/AmaurySalles/wild-links/blob/research/land-cover-biomes/docs/research/land-cover-biomes.md)) | LIS-L 2024 GDB read in place from the data.public.lu zip via GDAL `/vsizip//vsicurl/` with bbox (~80 s, no 2.4 GB download). Not the INSPIRE WFS: its 2024 export drops polygons with holes/multiple parts (37% of the box missing). Class codes kept raw. | `land_cover_city_2024.gpkg`, `class_areas.json`, `habitats_land_cover.json` (class at each Habitat + shares within 100 m) | gpkg ~830 MB git-ignored; JSON committed | CC0 |
| `invasives` | GRIIS-LU checklist; neobiota.lu lists | GBIF `species/search?datasetKey=a811c07f-206d-46b8-ad59-93af4e2ce7c0`. neobiota.lu has no API: save the HTML of `/ias-lists/black-list/`, `/watch-list/`, `/alert-list/` as they are. | JSON + HTML | small, committed | GRIIS CC BY; neobiota: assumed reusable, credit MNHNL |
| `names` | FR/EN names, Wikipedia titles, iNat/IUCN IDs per species | Wikidata Action API `wbsearchentities` / `haswbstatement:P846=<gbifKey>`, then `wbgetentities`. Avoid SPARQL (1 request a minute today). Run for chosen species only. | `names/<gbifKey>.json` | small, committed | CC0 |

Sources that run **for chosen species only** (iNaturalist photos and histograms, `names`) take a species list. Until the animals are picked, they run on the 10 trail-plan animals (one per Habitat).

## Manifest (per source)

```json
{
  "source": "age_bio",
  "fetched_at": "2026-12-03T21:40:00Z",
  "licence": "CC0-1.0",
  "files": [
    {"path": "lu-sw-bio-fish.csv", "url": "https://download.data.public.lu/…", "sha256": "…", "rows": 2722}
  ]
}
```

The card generator reads licences and URLs from the manifests to build the top-level `sources` list in `trail-stops-v2.geojson`.

## Build order and rough estimates

1. `config`, `http`, `snapshot`, `errors`, CLI: 45 min
2. `age_bio` + `age_layers` (needed for river Habitats and the demo Habitat 10): 60 min
3. `gbif_occurrences` (unblocks the Biome evidence sheet): 45 min
4. `mnhnl_checklists` + `eu_annexes` (sensitivity flags): 45 min
5. `anf_biotopes`: 30 min
6. `inaturalist` + `names` (needs the species list): 60 min
7. `invasives`: 20 min

Steps 2–5 are independent and can run in parallel across people.

## Done when

- `python -m pipeline fetch` runs all sources from a fresh clone and writes every manifest.
- A re-run changes only the `fetched_at` timestamps and any data that changed upstream.
- No personal names are in the snapshots, apart from photo credits.

## Open questions

- ~~neobiota.lu content licence~~ — assumed reusable (MNHNL runs it); credit neobiota.lu / MNHNL as source.
- ~~GBIF city box only, or also a national sample?~~ — **city box only** (decided).
- ~~`land_cover` dataset~~ — LIS-L 2024 GDB (decided in [Land cover classes as Biomes for Luxembourg City](https://github.com/AmaurySalles/wild-links/issues/16)).
