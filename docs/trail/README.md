# NaturTrail Lëtzebuerg: a biodiversity trail through Luxembourg City

A geocaching-style walk built on Luxembourg's open biodiversity data, made for the *Open Data x Biodiversity* hackathon at the GovTech Lab (pitch on Friday 4 December 2026).

Players start at the tourist office on Place Guillaume II and follow rough location hints to 10 small figurines fixed to walls in four habitats: river, forest, urban and grassland. Next to each figurine is a QR code. Scanning it opens a data story: the habitat, its main animals, sightings, fun facts and charts built from real data (river monitoring, sightings, records over time). Players answer 4 questions to earn that station's collectible digital card, one of the city's common animals. The trail ends at the Naturmusée in Grund: all 10 cards earn a free physical card deck (school children get one anyway), and the last screen points players to every dataset they used. Full journey: [`user-journey.md`](user-journey.md).

## Files

| Path | What it is |
|---|---|
| [`docs/trail/user-journey.md`](user-journey.md) | The user journey from the frontend team: 5 steps, flow and stages (4 Dec) |
| [`docs/trail/conversation-summary.md`](conversation-summary.md) | How the idea was developed, decisions taken and what is still open |
| [`docs/trail/trail-plan.md`](trail-plan.md) | The 10 animals and 10 stops, with sightings, quiz ideas and data sources |
| [`docs/trail/pitch-script.md`](pitch-script.md) | Timed 5-minute pitch script with the live demo in the middle |
| [`data/trail/trail-stops-v1.geojson`](../../data/trail/trail-stops-v1.geojson) | The 10 stops as map points plus the walking order (open in geojson.io or uMap) |
| [`data/trail/datasets-checklist.md`](../../data/trail/datasets-checklist.md) | Every dataset named in the hackathon slides, and whether the trail uses it yet |
| [`data/trail/hackathon-datasets.pdf`](../../data/trail/hackathon-datasets.pdf) | The same dataset list as a PDF with links |
| [`web/alzette-stop.html`](../../web/alzette-stop.html) | Demo stop 10 (grey heron at the Naturmusée) as a mobile page: scan, card, chart, quiz, collected card |
| [`web/river-quiz.html`](../../web/river-quiz.html) | River charts and quiz about the Alzette (fish, invasive species, water quality) |
| [`web/index.html`](../../web/index.html) | Web app skeleton: trail map with route, stations and card progress |
| [`web/station.html`](../../web/station.html) | Web app skeleton: one page per station (`?id=N`, the QR target): data story, quiz, earned card, wallet buttons |
| [`web/fixtures/trail-stops-v2.geojson`](../../web/fixtures/trail-stops-v2.geojson) | Placeholder v2 data with TBD content until issue #17 lands |
| [`web/wallet/`](../../web/wallet/) | Wallet passes built by `python -m pipeline wallet` (unsigned without `WALLET_APPLE_*` / `WALLET_GOOGLE_*` credentials) |

The two demo pages are single self-contained HTML files. Open them in a browser, ideally at phone width. The web app skeleton loads JSON, so serve it: `python -m http.server -d web`, then open http://localhost:8000.

## The trail

Draft list: stations and animals are still being finalised. Biome as in [`CONTEXT.md`](../../CONTEXT.md); the Land cover decision moved stations 2, 7, 8 and 10 (see `data/biomes/habitat_biomes.json`).

| # | Spot | Biome (v1 placeholder) | Animal |
|---|---|---|---|
| 1 | Place Guillaume II (tourist office) | Urban | Blackbird |
| 2 | Municipal Park (Stadpark) | Grassland / park | Blue tit |
| 3 | Parc Pescatore above Pfaffenthal* | Forest | Robin |
| 4 | Dräi Eechelen park woods* | Forest | Red squirrel |
| 5 | Alzette in Clausen | River | Mallard |
| 6 | Chemin de la Corniche / Bock | Urban | Common pipistrelle |
| 7 | Pétrusse valley lawns below Pont Adolphe* | Grassland | Green woodpecker |
| 8 | Pétrusse at Chapelle St-Quirin | River | Kingfisher |
| 9 | Rumm / Bisserweg walls, Grund | Urban | Common wall lizard |
| 10 | Naturmusée, Grund (finish)* | River | Grey heron |

About 6.5 km, roughly 2.5 hours with stops (estimate). Spots marked * are desk picks without a recorded sighting at that exact place and still need a walk-through.

## Data sources

- **GBIF**, including the Naturmusée (MNHNL) datasets: 55,675 animal records in Luxembourg City since 2015 were used to pick the animals and the "where spotted" points.
- **iNaturalist.lu**: citizen observations (counted through GBIF).
- **AGE river monitoring (LU-SW-BIO)** on data.public.lu: fish, macroinvertebrate, macrophyte and diatom raw CSVs. Raw files win over the AGE presentation figures.
- **AGE ecological status** of water bodies on the Geoportail.

See `data/trail/datasets-checklist.md` for the full list and the gaps.

## Status

This is a hackathon prototype. One stop (the grey heron) is built end to end; the other nine are planned. The demo pages still use national figures from the AGE slides; the raw LU-SW-BIO file is now in `data/sources/age_bio/` and wins where they disagree.
