# wild-links — domain context

## Glossary

- **Habitat** — one of the 10 places in Luxembourg City where we want people to stop and look, e.g. "Pétrusse at St-Quirin". Has coordinates and exactly one Biome. Identified by `habitat_id`.
  _Avoid_: Stop (it suggests a point on a course, not an environment).
- **Biome** — the type a Habitat belongs to, from LIS-L 2024 land cover: River & banks, Woods & bushes, Meadows & parks, Fields & vineyards, Town & stone. Paths (paved < 6 m wide) take the surrounding Biome; River & banks = water + AGE watercourses + 10 m. Built by `python -m pipeline biomes`.
- **Artifact** — the physical marker with a QR code placed at a Habitat.
- **Trail** — the walking order of the 10 Habitats, ending at the Naturmusée.
- **Habitat card** — info flashcard about the Habitat from a wildlife perspective: wildlife corridors, restoration projects, qualitative data about the local environment. Real data only.
  _Avoid_: Stop card.
- **Animal card** — flashcard about an animal found in the Habitat's Biome. ~5 per Habitat.
- **Quiz** — one per Habitat, built from real data.
- **Audience** — tourists and school children. All player-facing text is kid-friendly.
- **Enriched habitats file** — `data/trail/trail-stops-v2.geojson`, generated from v1 (the hand-edited input; file names kept as created). Holds per Habitat: `habitat_id`, `habitat_card` (kid_text + sourced facts), ~5 `animals`, `quiz`; top-level `sources`. The only file the frontend reads.

## Rules

- All card content is real (sourced from a named dataset) and relevant to the Habitat.
- Animal names shown: **Luxembourgish, French, English**. Missing LB names are listed for MNHNL.
- No 3D models for now.
- Photos keep their licence + credit; which licences to display is a frontend decision.
- Kid-friendly text is **drafted by AI from sourced facts only and approved by the team** before use.
- When sources disagree, **raw files win** over presentations or summaries (e.g. AGE LU-SW-BIO CSV over AGE slides).
- An animal is relevant to a Habitat when it is found in the Habitat's Biome.
- Biome membership is decided **by hand**, by crossing datasets. The pipeline supplies the evidence; people choose.
- **Sensitive species** = on an EU annex (Habitats Directive II/IV, Birds Directive I; exact species match plus group rules such as all bats) or LU red list CR/EN/VU. Not GBIF generalisation, not global IUCN. They appear at Biome level only: no exact places or dates, labelled "Protected, please don't disturb". Excluded if <5 city records since 2015 and CR/EN.
