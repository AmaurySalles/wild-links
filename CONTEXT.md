# wild-links — domain context

## Glossary

- **Habitat** — one of the 10 places in Luxembourg City where we want people to stop and look, e.g. "Pétrusse at St-Quirin". Has coordinates and exactly one Biome. Identified by `habitat_id`. The list of Habitats is not final.
  _Avoid_: Stop (it suggests a point on a course, not an environment). Players and the user journey call it a **station** or "figurine".
- **Biome** — the type a Habitat belongs to, from LIS-L 2024 land cover: River & banks, Woods & bushes, Meadows & parks, Fields & vineyards, Town & stone. Paths (paved < 6 m wide) take the surrounding Biome; River & banks = water + AGE watercourses + 10 m. Built by `python -m pipeline biomes`. The trail uses 4 (no Habitat in Fields & vineyards); players call these the "4 habitats".
- **Figurine** — the physical marker with a QR code placed at a Habitat.
  _Avoid_: Artifact.
- **Trail** — the walking order of the 10 Habitats, ending at the Naturmusée.
- **Data story** — the page a QR scan opens: Habitat card, the story animal with its sightings and fun fact, its seasonality, Charts, then the Quiz.
- **Habitat card** — info flashcard about the Habitat from a wildlife perspective: wildlife corridors, restoration projects, qualitative data about the local environment. Real data only.
  _Avoid_: Stop card.
- **Story animal** — the animal found in the Habitat's Biome and featured in its Data story. 1 per Habitat, the same animal as on its Collectible card.
- **Collectible card** — the one digital animal card a player earns at a Habitat by passing its Quiz. 1 per Habitat, 10 in all, each a common city animal. Which animals is not final.
  _Avoid_: Animal card (ambiguous with story animals).
- **Chart** — an interactive data visualisation in the Data story, built from a snapshot (e.g. water pollution, mollusc populations, blue tit sightings). A Quiz question can be about it.
- **Quiz** — 1 question per Habitat about its Data story, built from real data. No hints; wrong answers can be retried.
- **Card deck** — free physical deck of the 10 Collectible cards, handed out at the Naturmusée to players who collected all 10. School children get one anyway. The reward for incomplete collections is not defined yet.
- **Audience** — tourists and school children. All player-facing text is kid-friendly.
- **Enriched habitats file** — `data/trail/trail-stops-v2.geojson`, generated from v1 (the hand-edited input; file names kept as created). Holds per Habitat: `habitat_id`, `habitat_card` (kid_text + sourced facts), the Collectible card, `animals` (a list holding the 1 story animal, with `description`, `observation`, `fun_fact`, and conservation `status`, shown at the top of the station page), `seasonality` (iNaturalist observations per calendar month in Luxembourg), Chart data, `quiz` (a list holding 1 question), `story` (the station page's design copy, taken word for word from the Figma screens in `web/design/`: tagline, tags, sightings/stat/comparison text, quiz wording, image paths and the credited photo; optional layout fields: `tones` per screen, `badge_side`, `photo.layout`, `sightings.legend`, `stat.title`, `comparisons[].large`, `short_name`; only stations 5 and 8 have it so far, other stations fall back to the fields above); top-level `sources`. Fields without content yet are left out, not filled with placeholders. The only file the frontend reads. Exact shape: Card data format v2 ticket.

## Rules

- All card content is real (sourced from a named dataset) and relevant to the Habitat.
- Animal names shown: **English** only, with the scientific name.
- No 3D models for now.
- Photos keep their licence + credit; which licences to display is a frontend decision.
- Kid-friendly text is **drafted by AI from sourced facts only and approved by the team** before use.
- When sources disagree, **raw files win** over presentations or summaries (e.g. AGE LU-SW-BIO CSV over AGE slides).
- An animal is relevant to a Habitat when it is found in the Habitat's Biome.
- Biome membership is decided **by hand**, by crossing datasets. The pipeline supplies the evidence; people choose.
- **Sensitive species** = on an EU annex (Habitats Directive II/IV, Birds Directive I; exact species match plus group rules such as all bats) or LU red list CR/EN/VU. Not GBIF generalisation, not global IUCN. They are showcased like other animals, nearby places and dates included (the Biome-level-only rule was dropped on 4 December 2026, as exact habitat locations are no longer pinned), and labelled "Protected, please don't disturb". Excluded if <5 city records since 2015 and CR/EN.
