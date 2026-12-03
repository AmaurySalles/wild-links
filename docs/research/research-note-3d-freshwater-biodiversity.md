# 3D data for freshwater biodiversity in Luxembourg: research note

Audience: Administration de la gestion de l'eau (AGE) and Musée national d'histoire naturelle (MNHNL). Date: 2026-12-03.

## TL;DR
- **Sketchfab** hosts 3D models and has an API. MNHNL has 457 models there, and 448 of them are CC BY and downloadable. They are **almost all fossils**. There are **0 living freshwater species**.
- **AGE** publishes the actual freshwater life data: raw WFD electrofishing records with 35 fish/crayfish species at 191 sites from 2015 to 2023, with coordinates. Macrophyte, macroinvertebrate and phytobenthos records are published the same way. All CC0.
- **Gap:** only 7 of the 35 monitored species have any downloadable 3D model on Sketchfab, often a proxy of a related species. The 4 most widespread species have **none**: stone loach, brown trout, bullhead, minnow.
- **Opportunity:** an immersive "living rivers" experience that combines the ACT LiDAR terrain, AGE monitoring data and species models. The gaps become a scanning brief for MNHNL.

## 1. Sketchfab
- Web platform to host, view and embed 3D models, with AR/VR viewing in the browser.
- Data API v3: `GET https://api.sketchfab.com/v3/search?type=models&q=…&downloadable=true` and `GET /v3/models?user=<username>`. No auth to search. A token is needed to download (glTF/GLB).
- Downloadable models always carry a CC license, which must be shown in any app that uses them.

## 2. MNHNL on Sketchfab ([sketchfab.com/mnhnl](https://sketchfab.com/mnhnl))
| | |
|---|---|
| Models | 457 (448 CC BY + downloadable, 9 private/test) |
| Fossil / palaeo | ~424 (Toarcian marine reptiles and fish, Gasperich ammonites, holotypes) |
| Non-fossil | 33: lichens, mosses/ferns, Boletus, Vespa velutina nest, goose skulls, zoology skeletons, sandstone walls, test scans |
| Freshwater species | **0** |

The same scans are mirrored on data.public.lu (CC BY 4.0, some in .obj). Full list: `data/sketchfab_mnhnl_models.csv`.

## 3. AGE open data ([data.public.lu org](https://data.public.lu/en/organizations/administration-de-la-gestion-de-leau/))
152 datasets, almost all CC0, in GeoJSON, GPKG, SHP and pygeoapi. Most useful here:
- **Raw Monitoring Data for Biological Quality Elements** (published Oct 2026, CSV): fish + crayfish, macrophytes, macroinvertebrates and phytobenthos, at species level with lat/lon, date and abundance.
- WFD 2021 status layers: ecological status, (Bio) Poissons, Macrophytes, Macroinvertébrés, Hymo Continuité/Morphologie, transversal structures (barriers).
- Restoration measures: remeandering, riparian strips, removal of bank stabilisation.
- River network, catchments, Lac de la Haute-Sûre, real-time water levels.

Full list: `data/age_datasets.csv`.

## 4. Species ↔ 3D model coverage (fish monitoring)
The search used the scientific name, downloadable models only, and kept exact-name matches, falling back to genus. Coverage is a lower bound, because models titled only by common name are missed.

| Species (sites) | Model found |
|---|---|
| Barbatula barbatula — stone loach (148) | none |
| Salmo trutta fario — brown trout (146) | none |
| Cottus rhenanus — bullhead (138) | none |
| Phoxinus phoxinus — minnow (119) | none |
| Gobio gobio — gudgeon (92) | yes, CC BY |
| Pacifastacus leniusculus — signal crayfish, invasive (88) | none by sci. name; CC0 models exist under common name |
| Squalius cephalus — chub (88) | none |
| Leuciscus leuciscus, Scardinius erythrophthalmus, Esox lucius, Cyprinus carpio | yes |
| Barbus, Pseudorasbora, Anguilla, Carassius, Oncorhynchus | proxy or non-commercial only |

Other species relevant to Luxembourg that are not in this file:
- Freshwater pearl mussel (*Margaritifera margaritifera*): CC BY model by wattinstitution, plus a CC0 Smithsonian scan.
- Otter and Eurasian beaver: CC BY skeletons from the Mammal Research Institute PAS.
- Dipper: CC0.

Full table: `data/species_model_matches.csv`. Wider freshwater search: `data/sketchfab_freshwater_candidates.csv`.

## 5. Other 3D/spatial inputs
- **ACT LiDAR 2024:** more than 30 points/m², COPC point cloud, and a 0.5 m DTM as COG. Viewer at lidar.geoportail.lu. Good enough to reconstruct river valleys in 3D.
- **MNHNL observations:** about 5M records in Mdata and GBIF, covering amphibians, dragonflies and other groups not sampled by WFD.

## 6. Concept + stakeholder value
**"Living rivers" immersive map.** Fly down a LiDAR river valley, such as the Sûre or the Our (a pearl-mussel river). Along the way, show:
- the WFD ecological status as river colour;
- monitoring sites as markers, each with the 3D species that were actually caught there;
- barriers and restoration sites.

| Stakeholder | Value |
|---|---|
| AGE | Public-facing view of WFD status and restoration impact. Reuses its CC0 data as is. |
| MNHNL | Reuses its 3D pipeline and collections. The species gap list is a ready scanning brief: wet-collection fish such as stone loach, bullhead, trout and minnow, plus mussels. It also links its Mdata observations. |

## Open questions
- Does MNHNL hold wet-collection specimens of the top-10 fish, and can it scan them?
- Does AGE have photos or videos of sampling sites to use as textures?
- Target medium: web, VR headset or museum kiosk?
- Pilot river?

## Sources
- https://sketchfab.com/mnhnl · https://mnhn.public.lu/en/collections/digitalisation.html
- https://data.public.lu/fr/datasets/raw-monitoring-data-for-biological-quality-elements-in-luxembourg-rivers-and-streams/
- https://data.public.lu/en/datasets/?tag=lidar · https://sketchfab.com/developers/data-api/v3
- https://sketchfab.com/3d-models/freshwater-pearl-mussel-8fdd21622114473a9b683a4f0b127afb · https://3d.si.edu/collections/freshwater-mussels
