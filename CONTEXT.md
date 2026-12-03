# wild-links — domain context

## Glossary

- **Trail** — walking route through Luxembourg City made of 10 Stops, ending at the Naturmusée.
- **Stop** — a geographical location on the Trail, marked by an artifact with a QR code. Belongs to exactly one Biome.
- **Biome** — the habitat type of a Stop: water, grassland, urban, forest.
- **Stop card** — info flashcard about the Stop's place from a wildlife perspective: wildlife corridors, restoration projects, qualitative data about the local environment. Real data only.
- **Animal card** — flashcard about an animal found in the Stop's Biome. ~5 per Stop.
- **Quiz** — one per Stop, built from real data.

- **Audience** — tourists and school children. All player-facing text is kid-friendly.
- **Enriched stops file** — `data/trail/trail-stops-v2.geojson`, generated from v1 (the hand-edited input). Holds per Stop: habitat (kid_text + sourced facts), ~5 animals, quiz; top-level `sources`. The only file the frontend reads.

## Rules

- All card content is real (sourced from a named dataset) and relevant to the Stop.
- Animal names shown: **Luxembourgish, French, English**. Missing LB names are listed for MNHNL.
- No 3D models for now.
- Photos keep their licence + credit; which licences to display is a frontend decision.
- Kid-friendly text is **drafted by AI from sourced facts only and approved by the team** before use.
- When sources disagree, **raw files win** over presentations or summaries (e.g. AGE LU-SW-BIO CSV over AGE slides).
- An animal is relevant to a Stop when it is found in the Stop's Biome.
- Biome membership is decided **by hand**, by crossing datasets. The pipeline supplies the evidence; people choose.
- **Sensitive species** = on an EU annex (Habitats Directive II/IV, Birds Directive I; exact species match plus group rules such as all bats) or LU red list CR/EN/VU. Not GBIF generalisation, not global IUCN. They appear at Biome level only: no exact places or dates, labelled "Protected, please don't disturb". Excluded if <5 city records since 2015 and CR/EN.
