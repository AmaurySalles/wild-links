# Biodiversity trail: 10 animals and 10 stops (v1)

3 December 2026

## Summary

> **Update 4 Dec 2026.** Draft: stations and animals are still being finalised. Each station gives 1 collectible digital card after a 4-question quiz; all 10 cards earn a free physical card deck at the Naturmusée (see [`user-journey.md`](user-journey.md)). Biomes now come from LIS-L 2024 land cover ([`CONTEXT.md`](../../CONTEXT.md)); stations 2, 7, 8 and 10 change Biome (`data/biomes/habitat_biomes.json`). River figures below quote the AGE slides; the raw LU-SW-BIO CSV wins (e.g. 30,289 minnows, not 86,344; round goby 633→703, not 685→1,438). Pipistrelle and wall lizard are sensitive species; they are showcased like the others, labelled "Protected, please don't disturb".

The trail is a roughly 6.5 km route (about 2.5 hours with stops, estimate) from the tourist office on Place Guillaume II to the Naturmusée in Grund. It goes west to the Municipal Park, north to Parc Pescatore, down the panoramic lift to Pfaffenthal and the Dräi Eechelen woods, along the Alzette in Clausen, up the Corniche, down into the Pétrusse valley and east along the stream into Grund. It has 10 stops: 3 river, 3 urban, 2 forest, 2 grassland/park, and finishes inside the museum that holds the data.

The animals come from GBIF animal records inside a Luxembourg City box (lat 49.57 to 49.65, lon 6.07 to 6.19) since 2015: 55,675 records. The list is very bird-heavy, so I took the most-recorded species per habitat rather than the raw top 10, and swapped in a bat, a lizard and a squirrel so the card deck has variety. Every stop has at least one real 2026 sighting nearby unless marked **guess**.

## The 10 animals

&#91;embedded content: GBIF occurrence API, Luxembourg City box, animals, 2015 to 2026, fetched 3 Dec 2026\]

Blackbird, blue tit, robin, mallard and grey heron are all in the city's overall top 11. Left out from the top of the list: great tit (2,011), wood pigeon (1,475), carrion crow (1,427), chaffinch (1,395) and wren (1,256), mostly because they repeat a habitat or look too similar on a card. Kingfisher is the one pick for charm over numbers (rank 37). Good swaps: great tit, peacock butterfly (324, adds an insect), great spotted woodpecker (652), roe deer (321).

## The 10 stops

Stops run in walking order from the tourist office. Coordinates are figurine spots I picked from the map and need a walk-past check. "Recorded sighting" is a real GBIF record from 2026; **guess** means no record at that exact spot.

| # | Stop | Habitat | Animal | Figurine spot (lat, lon) | Recorded sighting nearby | Quiz idea (data) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Place Guillaume II, by the tourist office | Urban | Blackbird | 49.6106, 6.1307 | 19 Jan 2026, Av. J-P Pescatore (iNaturalist) | Bar chart of the city's most-recorded animals. Q: which animal has the most records? A: blackbird, 2,270 since 2015 |
| 2 | Municipal Park (Stadpark), near Villa Vauban | Grassland/park | Blue tit | 49.6110, 6.1219 | 23 Jan 2026 Stadpark (MNHNL) | Records per year and month. Q1: peak month? A: May, 1,237 of 3,594. Q2: records rose from 86 (2015) to 310 (2025); does that mean more blue tits? A: not necessarily, mostly more people recording |
| 3 | Parc Pescatore slope above Pfaffenthal (top of the panoramic lift) | Forest | Robin | 49.6157, 6.1300 | **guess** for this spot; 2026 records in Bonnevoie, Cents, Hesperange | Pie of who recorded the 1,723 robins (iNaturalist vs MNHNL vs others). Q: who collects most nature data? A: to compute |
| 4 | Dräi Eechelen park woods, below Fort Thüngen | Forest | Red squirrel | 49.6180, 6.1400 | **guess** for this spot; city hotspot is Cents forest edge (4 records Jan 2026, MNHNL) | Heat map of squirrel records. Q: which district has the most? A: Cents, to confirm on full data |
| 5 | Alzette in Clausen | River | Mallard | 49.6130, 6.1436 | 17 Jan 2026 Clausen (MNHNL); 29 Jan 2026 below the Bock (iNaturalist) | AGE invasive species table plus molluscs from LU-SW-BIO. Q: which invasive was caught most in 2020–2025? A: round goby, 1,438 (signal crayfish 1,084) |
| 6 | Chemin de la Corniche, by the Bock casemates | Urban | Common pipistrelle (bat) | 49.6115, 6.1360 | 4 Jul 2026 Grund; 5 Mar 2026 near Clausen | Records by month. Q: when do bats hibernate? A: to compute from GBIF (91 records since 2024) |
| 7 | Pétrusse valley lawns, below Pont Adolphe | Grassland | Green woodpecker | 49.6080, 6.1275 | **guess** for this spot; 4 Jan 2026 Bonnevoie-Sud (iNaturalist) | Map of its 712 city records. Q: does it feed in trees or on lawns? A: lawns, it eats ants (answer from biology, map shows parks) |
| 8 | Pétrusse stream at Chapelle St-Quirin | River | Kingfisher | 49.6061, 6.1357 | 6 Apr 2026 at St-Quirin; 25 Apr 2026 Alzette/Pétrusse | AGE ecological status map of this water body, 2015 vs 2021 (Geoportal). Q: did the status class improve? A: to pull from the dataset |
| 9 | Walls along Rumm and Bisserweg, Grund | Urban | Common wall lizard | 49.6106, 6.1375 | 9 Apr 2026 Rumm (iNaturalist); 3 Mar 2026 Bisserweg | Records by month. Q: in which months will you not see one? A: winter months, to compute from GBIF |
| 10 | Naturmusée, rue Münster, Grund, by the Alzette (finish) | River | Grey heron | 49.6096, 6.1346 | **guess** for Grund; 15 Jan 2026 Schläifmillen on the Alzette (MNHNL) | AGE electrofishing, 466 campaigns 2015–2025. Q: which fish is most numerous? A: minnow, 86,344 (stone loach 33,695; sculpin 25,940) |

The tour ends at stop 10 inside the Naturmusée, which suits the finale: players collect their card deck there and see where the data comes from (MNHNL collections and GBIF). The climbs are the panoramic lift (stop 3 to 4, downhill) and the Corniche (stop 5 to 6, uphill). Stops 7 to 9 backtrack a little along the Pétrusse, which is flat.

## Explore the data yourself

Every quiz card can end with an "Explore more" link to the portal its data came from, and the finale at the Naturmusée can show how they fit together. Most city records flow through the museum: citizen apps and bird portals feed [Mdata](https://mdata.mnhn.lu/), and the museum, as Luxembourg's national node, republishes to GBIF.

| Dataset | Who runs it | Used on the trail | Where to explore | Visualisation worth showing |
| --- | --- | --- | --- | --- |
| [GBIF](https://www.gbif.org/occurrence/search?country=LU) | Global network; MNHNL is Luxembourg's node | All species counts; 2026 sightings at every stop | Occurrence search filtered to Luxembourg, with map and charts | The occurrence heat map, and the [GBIF country report for Luxembourg](https://analytics-files.gbif.org/country/LU/GBIF_CountryReport_LU.pdf) (top datasets and contributors) |
| [iNaturalist.LU](https://inaturalist.lu/observations?place_id=8147&subview=map) | MNHNL's national gateway, since April 2021 | Sightings at stops 1, 5, 7, 9 | Observations map; [place pages](https://inaturalist.lu/places) list every species per place | Photo grid of city records; species pages with a seasonality chart |
| [Mdata](https://mdata.mnhn.lu/) | MNHNL | MNHNL records at stops 2, 4, 5, 10 | Table, map or export of about 5 million Luxembourg observations | Species map on a 1 km or 5 km grid |
| [ornitho.lu](https://www.ornitho.lu/) | natur&ëmwelt, with the German DDA | Bird records, via Mdata | Bird reports since end 2011 | Latest sightings and analyses pages |
| [Observation.org (LU)](https://lu.observation.org/) | Citizen platform; MNHNL partner since 2023 | Records via Mdata | Observations and species pages | Species distribution maps |
| [AGE water layers on Geoportail](https://map.geoportail.lu/theme/eau?lang=en) | Administration de la gestion de l'eau | Stop 8 (ecological status) | Water theme map; [ecological status 2021](https://features.geoportail.lu/collections/2516?f=html) layer | Rivers coloured by status class 1 to 5; no Luxembourg surface water body reaches good ecological status ([AGE en chiffres 2025](https://eau.gouvernement.lu/dam-assets/publications/2025/age-en-chiffres-2025.pdf)) |
| AGE monitoring on data.public.lu | Administration de la gestion de l'eau | Stops 5 and 10 (invasives, fish) | [Fish](https://data.public.lu/en/datasets/water-framework-directive-fish-2015/) and [macroinvertebrate](https://data.public.lu/en/datasets/macrobenthos-2015/) datasets, open download | Station maps on Geoportail |
| [NATUDATA](https://www.sig-gr.eu/fr/cartes-thematiques/environnement/biodiversite0/biodiversite.html) | Greater Region GIS | Not used yet; a bonus for the finale | Protected species across the Greater Region | Cross-border distribution maps |

The AGE finding makes a strong last river question: the Alzette and Pétrusse look green, yet none of the country's rivers is in good ecological status.

## Sources and caveats

- Species counts: [GBIF occurrence API](https://api.gbif.org/), kingdom Animalia, country LU, box lat 49.57–49.65 / lon 6.07–6.19, years 2015–2026. The box is a rectangle, so it also catches Hesperange and edges of Strassen and Bertrange.
- iNaturalist could not be queried directly from here, but its research-grade records are already inside GBIF, so they are counted.
- Recent sightings: GBIF records dated 2026 (iNaturalist, MNHNL General recording, and two other observation datasets).
- River quizzes: AGE presentation of 3 Dec 2026 (electrofishing summary, invasive species table) and the LU-SW-BIO raw monitoring data on data.public.lu.
- "Most recorded" is not "most common": birds near paths and gardens get logged far more than shy or nocturnal animals. That makes a good last quiz question.
- Route length and walking time are estimates; the coordinates are desk picks, not site checks.

## Open questions

- [x] Decided: keep the compact 6.5 km route; no detour to the Cents / Schläifmillen forest edge.
- [ ] Swap any animal? Great tit, peacock butterfly or roe deer are ready alternates.
- [x] Does the pitch need a real map, or is the stop table plus the map file enough for the demo?
