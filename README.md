# wild-links

Physical artifacts around Luxembourg City. Scan a QR code → flashcard + live data from the relevant biodiversity databases. Users never go to a database; the database comes to them.

Each station links the datasets for one spot: GBIF taxon keys, AGE water body code, biotope / Natura 2000 ID, invasive-species status, 3D model.

Stakeholders: Administration de la gestion de l'eau (AGE), Musée national d'histoire naturelle (MNHNL).

## Layout
- `planning/` — next steps
- `docs/trail/` — hackathon trail concept: overview, 10-stop trail plan, pitch script, conversation summary
- `web/` — prototype mobile pages: grey heron demo stop, Alzette river quiz
- `data/trail/` — trail stops (GeoJSON) and dataset checklist
- `docs/research/` — background research (Sketchfab / 3D data, dataset linkage)
- `data/` — exported catalogues and AGE fish monitoring CSV (CC0)
- `scripts/` — data fetchers (Sketchfab, species ↔ model matching)

## Data sources
GBIF · iNaturalist · mdata.mnhn.lu · ipt.mnhn.lu · ChecklistBank · neobiota.lu · Geoportail / data.public.lu · Sketchfab
