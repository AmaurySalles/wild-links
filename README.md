# wild-links

Physical artifacts around Luxembourg City. Scan a QR code → flashcard + live data from the relevant biodiversity databases. Users never go to a database; the database comes to them.

Each station links the datasets for one spot: GBIF taxon keys, AGE water body code, biotope cadastre, land cover Biome, invasive-species status. Passing a station's 4-question quiz earns its collectible digital card; all 10 earn a free physical card deck at the Naturmusée. Journey: [`docs/trail/user-journey.md`](docs/trail/user-journey.md).

Stakeholders: Administration de la gestion de l'eau (AGE), Musée national d'histoire naturelle (MNHNL).

## Layout
- `planning/` — next steps
- `docs/trail/` — hackathon trail concept: overview, user journey, 10-stop trail plan, pitch script, conversation summary
- `web/` — prototype mobile pages: grey heron demo stop, Alzette river quiz
- `data/trail/` — trail stops (GeoJSON) and dataset checklist
- `docs/research/` — background research (Sketchfab / 3D data, dataset linkage)
- `data/` — exported catalogues and AGE fish monitoring CSV (CC0)
- `scripts/` — data fetchers (Sketchfab, species ↔ model matching)

## Data sources
GBIF · iNaturalist · mdata.mnhn.lu · ipt.mnhn.lu · ChecklistBank · neobiota.lu · Geoportail / data.public.lu · Sketchfab

## Pipeline (fetch snapshots)

Plan: [`docs/plans/pipeline-skeleton.md`](docs/plans/pipeline-skeleton.md). Glossary: [`CONTEXT.md`](CONTEXT.md).

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pipeline list                          # available sources
.venv/bin/python -m pipeline fetch                         # all sources
.venv/bin/python -m pipeline fetch --source gbif_occurrences --source age_bio
```

Each source writes raw snapshots to `data/sources/<source>/` plus a `manifest.json` (URL, fetched_at, licence, sha256, rows). Files over 5 MB are listed in that folder's `.gitignore`; big downloads are cached in `data/sources/_cache/` (git-ignored). `land_cover` pages ~1 GB from the LIS-L 2024 WFS on first run (resumable).
