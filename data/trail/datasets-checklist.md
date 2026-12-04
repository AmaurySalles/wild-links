# Datasets mentioned in the hackathon slides

Checked on 3 December 2026 against these files in the project folder: `trail/trail-stops-v1.geojson`, `demo-stop/alzette-stop.html` (the heron stop) and `river-quiz/river-quiz.html` (the river charts). I found no trail document or pitch deck in the folder, so the Trail and Pitch columns only reflect the geojson.

Key: **Used** = the data itself is in our work · **Slide only** = we quote numbers from a slide, not from the dataset · **Linked** = we only link to it · **Gap** = not used anywhere yet

Slide files: **AGE** = AGE_PRES_Hackathon2026_THO_261130_1.0.pdf · **MNHNL** = hackathon x biodiv.pdf · **Event** = hackathon-biodiversity-v0.3.pdf

## Update, 4 December 2026

The pipeline (`python -m pipeline fetch`, see [`docs/plans/pipeline-skeleton.md`](../../docs/plans/pipeline-skeleton.md)) now holds raw snapshots in `data/sources/`, so the "Slide only" and "Gap" labels below are out of date for these:

- **AGE LU-SW-BIO** (rows 1, 1a–1e): fish, macroinvertebrates, macrophytes, diatoms raw CSVs in `age_bio/`. Raw files win over the slides.
- **AGE layers** (rows 2, 3): ecological status 2021, ecological potential, fish 2021, restoration measures, weirs, connectivity, flood zones in `age_layers/`.
- **MNHNL checklists** (rows 5c, 5f, 11): LB bird names, reptile atlas, red lists (breeding birds, Odonata, Orthoptera, Amphibia), bats, in `mnhnl_checklists/`.
- **Biotope cadastre** (row 5h) and remarkable trees, public forests, quiet areas in `anf_biotopes/`.
- **GBIF** (row 5): 55,675 city animal records 2015–2026 in `gbif_occurrences/`.
- **iNaturalist** (row 6): LU photos and month histograms in `inaturalist/`.
- **neobiota.lu and GRIIS-LU** (row 12) in `invasives/`.
- New, not in the slides: **LIS-L 2024 land cover** (`land_cover/`, defines the Biomes) and **EU annexes** (`eu_annexes/`, sensitive species).
- Row 10 (3D scans): out of scope for now.

## Water agency data (AGE)

| # | Dataset | Where to find it | Slide file | Status in our work |
|---|---|---|---|---|
| 1 | Raw monitoring data for biological quality elements in Luxembourg rivers and streams (LU-SW-BIO): fish, macroinvertebrates, macrophytes and diatoms, 2015–2025 | data.public.lu, search "LU-SW-BIO" | AGE | **Slide only / Linked.** Fish and invasive counts come from the slide summary. The raw file has not been downloaded because data.public.lu was blocked from here. |
| 1a | ↳ Fish electrofishing counts (466 campaigns, 148 sites) | inside LU-SW-BIO | AGE | **Slide only.** Used in the heron stop and river quiz. |
| 1b | ↳ Invasive species counts (round goby, signal crayfish, etc.) | inside LU-SW-BIO | AGE | **Slide only.** River quiz chart and heron stop. |
| 1c | ↳ Macroinvertebrates, genus level, I2M2 index (includes molluscs) | inside LU-SW-BIO | AGE | **Gap.** Needed for the mollusc quiz. |
| 1d | ↳ Diatoms, IPS pollution sensitivity index | inside LU-SW-BIO | AGE | **Gap.** The river quiz shows the IPS scale, but the three Alzette values are placeholders. |
| 1e | ↳ Macrophytes (water plants), IBMR index | inside LU-SW-BIO | AGE | **Gap** |
| 2 | Ecological status of water bodies, classes 1–5 (river basin management plans 2015 and 2021) | Geoportail (water section) and data.public.lu | AGE | **Gap.** Only the class colours are used. |
| 3 | GIS data: (Bio) Poissons 2021 (fish assessment by site) | data.public.lu | AGE | **Gap** |
| 4 | Water maps on the Geoportail | geoportail.lu | AGE | **Gap** |

## Naturmusée data (MNHNL)

| # | Dataset | Where to find it | Slide file | Status in our work |
|---|---|---|---|---|
| 5 | GBIF: Luxembourg datasets (58 published by MNHNL) | gbif.org, api.gbif.org | MNHNL, Event | **Used.** All 10 trail animals have a GBIF species key, and the heron stop links to GBIF occurrences. |
| 5a | ↳ Collections and observation data of the MNHNL (about 1.4M occurrences) | GBIF | MNHNL | **Used** indirectly through GBIF search |
| 5b | ↳ Bird Ringing Records from Luxembourg (about 900k occurrences) | GBIF | MNHNL | **Gap.** A good fit for the blue tit stop. |
| 5c | ↳ Common bird names Luxembourg (Luxembourgish names) | GBIF | MNHNL | **Gap.** Could add Luxembourgish names to the cards. |
| 5d | ↳ Red List of the Vascular Plants of Luxembourg 2025 | GBIF | MNHNL | **Gap** (plants; optional) |
| 5e | ↳ Working checklist of Macro-Lepidoptera (butterflies and moths) | GBIF | MNHNL | **Gap** (optional) |
| 5f | ↳ Atlas of the reptile fauna of Luxembourg | ipt.mnhn.lu / GBIF | MNHNL | **Gap.** Fits the wall lizard stop. |
| 5g | ↳ Atlases: mosquitoes 2023, ants 2021, Auchenorrhyncha (leafhoppers), Cantharidae 2024, Cerambycidae 2018 | ipt.mnhn.lu / GBIF | MNHNL | **Gap** (optional) |
| 5h | ↳ Biodiversity monitoring MECDD; biodiversity weekend observations; biotope cadastre of open landscapes (all Recorder-Lux) | ipt.mnhn.lu / GBIF | MNHNL | **Gap.** The biotope cadastre could back up the habitat labels. |
| 6 | iNaturalist.lu citizen observations (about 500k) | inaturalist.lu, api.inaturalist.org/v2 | MNHNL | **Linked.** The heron stop links to it. No "last seen" data pulled yet. |
| 7 | mdata.mnhn.lu (observation data portal) | mdata.mnhn.lu | MNHNL | **Gap** |
| 8 | MNHNL IPT data server (all MNHNL datasets, RSS feed) | ipt.mnhn.lu | MNHNL | **Gap** |
| 9 | Specimen collection data (digitised specimens) | data.public.lu, IPT, GBIF | MNHNL | **Gap.** Specimen photos could serve as card art. |
| 10 | 3D scans of specimens (photogrammetry) | data.public.lu, sketchfab.org | MNHNL | **Gap.** Could give a 3D view on each card. |
| 11 | Checklists of species (presence, conservation status, invasive) | ipt.mnhn.lu, gbif.org, checklistbank.org, publications | MNHNL | **Gap** |
| 12 | neobiota.lu (invasive species alert list) | neobiota.lu | MNHNL | **Gap.** Fits the invasive species quiz. |
| 13 | Linked open data: ludap.lu, wikidata.org, bionomia.org, catalogueoflife.org | as named | MNHNL | **Gap** (optional, could supply images and facts for cards) |

## General portal (event slides)

| # | Dataset | Where to find it | Slide file | Status in our work |
|---|---|---|---|---|
| 14 | data.public.lu open data portal (API at data.public.lu/api/1/) | data.public.lu | Event, MNHNL | **Linked.** Optional: publish the trail there as a "reuse". |
