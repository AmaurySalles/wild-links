# Sources for Stop cards

Resolves #5. Probed 2026-12-03.

**Question:** for each of the 10 Stops in `data/trail/trail-stops-v1.geojson`, which open datasets give wildlife corridors, restoration projects and qualitative facts about the local environment?

**Method.** I queried the Geoportail OGC API (`https://features.geoportail.lu/collections/{id}/items?bbox=…`) for 60+ candidate layers in the trail bounding box. I downloaded the ANF biotope cadastre shapefiles (open landscape and forest, situation 2025). I then measured the distance from each Stop to every feature, using a local metric projection for the OGC layers and EPSG:2169 with shapely for the cadastre. The distances below are from Stop point to feature edge (0 m means the Stop is inside the feature). I read the AGE fact sheets ("Steckbriefe") the features link to. Raw downloads are in `data/sources/research-stop-cards/` (gitignored).

**Licence.** Every dataset below is **CC0** on data.public.lu unless marked otherwise. Short names for the sources used in the tables:

| Key | Dataset (publisher) | URL |
|---|---|---|
| **CONN** | Concept of aquatic habitat connectivity, "Strahlwirkungskonzept 2020", functional elements 2021 (AGE) | https://data.public.lu/fr/datasets/concept-of-aquatic-habitat-connectivity/ · OGC `1469/351` |
| **WB** | Masses d'eau de surface 2021 (AGE) | https://data.public.lu/fr/datasets/masses-deau-de-surface-2021-cours-deau/ · OGC `2091` |
| **ECO21** | L'état écologique des masses d'eaux de surface 2021 (AGE) | https://data.public.lu/fr/datasets/letat-ecologique-des-masses-deaux-de-surface-2021/ · OGC `2516` |
| **POT21** | Potentiel écologique 2021 (AGE) | https://data.public.lu/fr/datasets/potentiel-ecologique-2021/ · OGC `2517` |
| **BIO21** | EQ biologiques 2021 / (Bio) Poissons 2021 / (Bio) Macroinvertébrés 2021 (AGE) | https://data.public.lu/fr/datasets/eq-biologiques-bio-appreciation-globale-2021/ · https://data.public.lu/fr/datasets/bio-poissons-2021/ · OGC `2520`/`2525`/`2524` |
| **REM** | Reméandrage et restauration du lit du cours d'eau (AGE, measure HY MO.05) | https://data.public.lu/fr/datasets/remeandrage-et-restauration-du-lit-du-cours-deau/ · OGC `2098` |
| **STRUCT** | Introduction d'éléments structurels dans le lit du cours d'eau (AGE, HY MO.01) | https://data.public.lu/fr/datasets/introduction-delements-structurels-dans-le-lit-du-cours-deau/ · OGC `2094` |
| **HYD** | Rétablissement … conditions hydrologiques proche de l'état naturel (AGE, HY WA.01) | https://data.public.lu/fr/datasets/retablissement-et-protection-de-conditions-hydrologiques-proche-de-letat-naturel/ · OGC `2103` |
| **QBW** | Cartographie des ouvrages transversaux 2021 (AGE). The measure layer "Rétablissement de la continuité écologique – ouvrages transversaux" (OGC `2092`) has no data.public.lu page found, so its licence is unverified. | https://data.public.lu/fr/datasets/cartographie-des-ouvrages-transversaux-2021/ · OGC `2492` |
| **MORPH** | Cartographie du milieu physique 2021 [5 classes] (AGE). The section fact sheets are from the 2019–2020 survey. | https://data.public.lu/fr/datasets/cartographie-du-milieu-physique-2021-evaluation-en-5-classes/ · OGC `2226` |
| **HQ100** | Flood hazard maps (100 year flood) (AGE) | https://data.public.lu/fr/datasets/flood-hazard-maps-100-year-flood/ · OGC `3262/7` |
| **F1995** | Floodplain 1995 flood event Alzette (AGE) | https://data.public.lu/fr/datasets/floodplain-1995-flood-event-alzette/ · OGC `642` |
| **WBK** | Cadastre des biotopes du milieu forestier, situation 2025 (ANF) | https://data.public.lu/fr/datasets/cadastre-des-biotopes-du-milieu-forestier/ |
| **OBK** | Cadastre des biotopes du milieu ouvert, situation 2025 (ANF) | https://data.public.lu/fr/datasets/cadastre-des-biotopes-du-milieu-ouvert/ |
| **TREES** | Arbres remarquables (ANF) | https://data.public.lu/fr/datasets/arbres-remarquables/ · OGC `419` |
| **FOR** | Forêts publiques (ANF) | https://data.public.lu/fr/datasets/forets-publiques/ · OGC `677` |
| **QUIET** | Potential quiet areas ("Oasis urbaines calmes potentielles 2024") (AEV) | https://data.public.lu/fr/datasets/environmental-noise-potential-quiet-areas/ · OGC `3040`. Fact sheets: `http://www.aev.etat.lu/noise_emwelt.data/reportQuietArea2024/AEV_QuietAreas2024_Steckbriefe_SO0{1,4}_Zentrum.pdf` |
| **VDL** | Ville de Luxembourg, "The Pétrusse Valley" (web page, not a dataset; © VdL) | https://www.vdl.lu/en/node/199814 |

**Reading the codes**

- **WFD classes** (ECO21, POT21, BIO21): 1 = high … 5 = bad.
  - ECO21 shows `./.` for heavily modified water bodies ("HMWB"). The Pétrusse VI‑13.1.1.b and the Alzette VI‑3 both count as heavily modified, so their verdict is in POT21.
- **QBW weir passability**: 1–5 scale. Classes 3–5 are "significant" barriers (definition from the AGE weir fact sheet).
- **CONN element types**:
  - Kernlebensraum = core habitat.
  - Trittstein = stepping stone.
  - Verbindungsstrecke = connecting stretch, where passability is the key requirement.
- **WBK habitat codes** (labels from ANF symbology):
  - `BK13` = Peuplements d'arbres feuillus (broadleaf stands).
  - `8210` = Végétation chasmophytique des pentes rocheuses calcaires (vegetation on calcareous rock slopes, an EU Annex I habitat).
  - `9130` = Hêtraies de l'Asperulo-Fagetum (woodruff beech forest, EU Annex I).
  - `BK23` = Futaies mélangées de chêne (mixed oak high forest).
  - Each polygon has a rating `A`/`B`/`C` (`E_BEWERT_1`). The files don't include a legend for it.

## Per Stop

### Stop 1 — Place Guillaume II (urban)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| QUIET | SO 01 "Petrus- und Alzettetal" (170 m) | The Pétrusse and Alzette valleys form a ~106 ha "landscape park" quiet area. Noise there is mostly under 55–60 dB(A), and AEV rates it "sehr hoch" (very high). |
| CONN / WB | Pétrusse VI‑13.1.1.b, SWK_FE_163_1 (247 m) | From the valley edge you look down on the Pétrusse, a 2.6 km wildlife "connecting stretch" for river life. |
| TREES | #128 *Fagus sylvatica* (268 m); #134 *Aesculus hippocastanum* (271 m) | Two state-listed remarkable trees, a beech and a horse chestnut, stand within 300 m. |

Weak Stop: there is no site-specific dataset at the square itself (see Gaps).

### Stop 2 — Municipal Park / Stadtpark (grassland)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| QUIET | SO 04 "Parc de la Ville – Parc Edmond Klein" (0 m, inside) | The park is a ~14.4 ha city oasis with "a large stock of trees" and water areas. Noise is 55–60 dB(A) throughout, and its overall rating is "very high". |
| QUIET | SO 04 "Vernetzung" (networking) rating "hoch" | Together with nearby green areas (SO 01, 07, 08), the park links up the city's network of quiet green spaces. |
| TREES | #130/#131 *Sequoiadendron giganteum* (371/390 m) | Two remarkable giant sequoias grow ~400 m away. They are outside the 300 m test, so use only if the route passes them. |

No biotope cadastre polygons, Natura 2000 sites or ZPIN zones are within 300 m.

### Stop 3 — Parc Pescatore above Pfaffenthal (forest)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| WBK | BK_423022016, `BK13` broadleaf stand, 2.2 ha, rated B, surveyed 31/10/2019 (0 m) | The Stop sits inside a protected forest biotope (Art. 17, nature protection law 2018), a broadleaf stand rated B. |
| TREES | #129 *Fagus sylvatica*, interest "paysager" (91 m) | A state-listed remarkable beech stands ~90 m away. |
| CONN / QBW | Alzette SWK_FE_248 (156 m); weir 009_0354_QBW_01 above the "rote Brücke", 1 m drop, passability class 4 (191 m) | Below in Pfaffenthal, a 1 m weir on the Alzette is a "strongly restricted" barrier for fish. AGE plans to make it passable. |
| FOR | Commune forest "LUXEMBOURG-BAMBËSCH, CNE." (30 m) | (Supporting fact only: public forest ownership.) |

### Stop 4 — Dräi Eechelen park woods (forest)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| FOR | "TROIS GLANDS, DOM." state domain forest, 18.55 ha (0 m) | These woods are an 18.5 ha state-owned forest, the "Trois Glands" domain. |
| WBK | BK_423022008, `BK13`, 9.5 ha, rated B (86 m); BK_422222167, `BK23` mixed oak, rated B (179 m) | Protected broadleaf and mixed-oak woodland biotopes cover the slopes below. |
| WBK | `8210` rock-slope vegetation BK_423022013 / 011 (211–218 m) | The fortress rock faces carry an EU-protected habitat: plant communities growing in crevices of limestone cliffs. |

### Stop 5 — Alzette in Clausen (water)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| CONN | SWK_FE_1120 "Trittstein" (stepping stone), 500 m (6 m) | This stretch is a planned "stepping stone" for river wildlife. Its banks are fortified along 100 % of the 500 m and there is no riparian buffer strip (AGE fact sheet). |
| STRUCT | LuxMaPro 4421 "Alzette – Clausen – from N1 to Gronn", 500 m, HY MO.01 (6 m) | Restoration plan: AGE wants to place structural elements (stones, wood) in the riverbed here to create habitat. |
| POT21 / BIO21 | VI‑3 Alzette, potential 5; fish 4; macroinvertebrates 5 | Officially the Alzette's ecological potential is "bad" (5/5), and its fish community scores 4/5. |
| WBK | `9130` beech forest BK_422222015, rated A (203 m); `8210` rock vegetation BK_423022001 (97 m) | An A-rated woodruff beech forest (EU habitat 9130) and protected rock-face vegetation are within 200 m. |
| HQ100 / F1995 | HQ100 depth class "2.0 m – 4.0 m" (0 m); F1995 polygon #38 (0 m) | In a 100-year flood this spot would be under 2–4 m of water. It was flooded in 1995. |

### Stop 6 — Chemin de la Corniche / Bock (urban)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| CONN | SWK_FE_1121 "Verbindungsstrecke", 900 m (60 m) | The Alzette below is a 900 m wildlife connecting stretch. It has 2 weirs, and 44 % of it is backed-up (impounded) water. |
| QBW | 009_0372_QBW_01, weir below Neumünster Abbey, drop 1.10 m, overall passability class 4 "stark eingeschränkt" (strongly restricted) (159 m) | The 1.1 m weir at Neumünster Abbey is a serious barrier for fish and sediment. AGE plans to make it passable. |
| HYD | LuxMaPro 5384 "along Abbaye Neumünster", 300 m (71 m) | AGE is studying a return to more natural flow along the abbey. |
| WBK | BK_423022019 `BK13`, rated B (55 m) | Protected broadleaf woodland clings to the Bock slopes. |
| TREES | #127 *Acer pseudoplatanus*, Pfaffenthal (84 m) | A remarkable sycamore stands just below the Corniche. |

### Stop 7 — Pétrusse valley lawns below Pont Adolphe (grassland)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| REM | LuxMaPro 4681, HY MO.05 "Péitruss – Gronn – 1 – from the Pétrusse/Alzette mouth to the church at Hollerich", 2,500 m (65 m) | The whole 2.5 km of the Pétrusse here is a WFD remeandering and bed-restoration measure. |
| VDL | Phase 2: former Bourbon lock → rue d'Anvers | Phase 2 (from spring 2025, ~2.5 years, €14.99 M incl. VAT) removes the concrete bed. At least 56 new trees will be planted and 4 new bridges built. |
| QBW | 555_0009_QBW_01 smooth ramp, H 0.45 m, class 3 (65 m); 555_0008_QBW_01 movable weir, H 0.8 m, class 3 (95 m) | Small weirs along this stretch still partially block fish (class 3). |
| QUIET | SO 01 Petrus- und Alzettetal (0 m) | The Stop is inside the ~106 ha quiet "landscape park" of the two valleys. |
| MORPH | Section 555_0009, overall class 5 of 5 (65 m) | Survey before the restoration: the channel was classed as entirely altered (worst class). |

### Stop 8 — Pétrusse at Chapelle St‑Quirin (water)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| ECO21 / POT21 | VI‑13.1.1.b, station L108030A03 "PÉTRUSSE – Parc Minigolf" (15 m); ECO21 `./.`, POT21 = 5 | This is an official WFD monitoring station. In 2021 the river's ecological potential was "bad" (5/5). |
| BIO21 | Same station: biology 5, fish 5, macroinvertebrates 5 | In 2021 fish and invertebrate communities here all scored "bad". Upstream VI‑13.1.1.a (Merlerbaach) also scored 5. |
| CONN | SWK_FE_163_1 "Verbindungsstrecke", 2,600 m (12 m) | Before restoration this 2.6 km corridor had 21 weirs, a 117 m culvert and a sealed bed along 100 % of its length (fact sheet, Strahlwirkungskonzept 2020). |
| VDL | Phase 1 (2020–2024): Alzette mouth → Bourbon lock | Restored 2020–2024: the Pétrusse left its 1930s concrete channel and now meanders between natural-stone banks. |
| MORPH | Section 555_0002, surveyed 21/04/2019: overall 7/7 "vollständig" (completely altered); "glatte Gleite" (smooth chute) weir (12 m) | In 2019 the bed was silt over a closed concrete floor, with no substrate diversity. That is the "before" picture. |
| QBW | 555_0002_QBW_01 smooth chute, H 0.4 m, class 3 "teilweise beeinträchtigt" (partially impaired) (16 m) | A 40 cm concrete chute below the viaduct was rated partially passable for fish. |

### Stop 9 — Rumm / Bisserweg walls, Grund (urban)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| QBW | 009_0372_QBW_01 Neumünster weir, H 1.10 m, class 4 (95 m) | The Alzette weir next to the walls is a 1.1 m drop rated a "strongly restricted" barrier (class 4) for river wildlife. |
| CONN | SWK_FE_1121 (75 m); SWK_FE_1120 stepping stone (118 m) | The river here is a wildlife corridor between two "stepping-stone" stretches. |
| HQ100 / F1995 | depth class "0 – 0.5 m" (32 m); F1995 #39 (41 m) | The flood line of 1995 and of a 100-year flood reaches within ~40 m. |
| MORPH | Sections 009_0372/0373, class 5 of 5 (75 m) | The Alzette bed in Grund is classed as heavily altered. |

### Stop 10 — Naturmusée, Grund (water)
| Dataset | Feature (distance) | Card-ready fact |
|---|---|---|
| CONN | SWK_FE_1121 "Verbindungsstrecke", 900 m (50 m) | The museum sits on the Alzette wildlife corridor: 900 m long, with 2 weirs and 44 % impounded water. |
| POT21 / BIO21 | VI‑3 Alzette: potential 5, fish 4, macroinvertebrates 5 | The Alzette's ecological potential was rated "bad" in 2021. |
| HQ100 / F1995 | depth class "0 – 0.5 m" (38 m); F1995 #40 (38 m) | The museum stands at the edge of the 1995 flood area. |
| HYD | LuxMaPro 5384, along Neumünster Abbey (235 m) | AGE is studying a more natural water regime next door. |

## Checked, nothing within the trail bbox (~1.5 km)

These layers returned no features near the Stops:

- Natura 2000 ZSC (`540`)
- Natura 2000 ZPS (`533`)
- ZPIN déclarées / à déclarer (`804`/`805`)
- Ramsar (`3460`)
- Zone verte interurbaine (`409`)
- PAG biotopes (`698/11–13`)
- Sentiers nature (`316`)
- "Itinéraire État de la nature" (`1857`)
- Riparian-strip measure (`2099`): its only nearby feature is the upper Pétrusse, Friedhof Hollerich → Merl.
- OBK open-landscape biotopes: no polygons within 300 m of any Stop.

"Noyaux d'habitat" (`2715/7`) measures human settlement density, not wildlife habitat. Ignore it.

## Gaps

- **Stops 1 and 2 (urban/park):** no wildlife-corridor or restoration data on site. The only usable sources are the AEV quiet areas and the ANF remarkable trees. Ville de Luxembourg publishes no tree or green-space dataset on data.public.lu (its 19 datasets are mobility, air, energy, playgrounds and the like). Option: add GBIF occurrence counts per Stop (see `docs/research/data-linkage-luxembourg-biodiversity.md`).
- **Pétrusse data predates the restoration.** The AGE hydromorphology survey (2019–2020), the connectivity concept (2020) and the 2021 WFD scores all describe the river *before* Phase 1 was completed. Cards must say "before restoration".
- **No primary dataset records the Pétrusse renaturation.** It appears only as a planned WFD measure (REM 4681) and on the VdL web page and press. I could not read the AGE brochure (`https://eau.gouvernement.lu/dam-assets/publications/2023/petrusse/ptrusse-en-final.pdf`) because the server timed out. The VdL page also names no species that returned.
- **Bourbon lock location not verified.** It is the Phase 1/2 boundary. Stop 8 is clearly in Phase 1 (mouth → Bourbon lock). Stop 7 (below Pont Adolphe) may be in either phase.
- **No legend found** for the WBK `A/B/C` rating or the `E_SUBTYP` code. Also no licence page found for OGC `2092` (weir measures) or for `2488` (monitoring network; the HVD "WFD monitoring network SWB (2021‑2026)" on data.public.lu is the likely CC0 source).
- **Land wildlife corridors** (e.g. bat or terrestrial networks): no open layer found for the city. The connectivity concept covers aquatic habitats only.
- **Species-level data per Stop** are out of scope here. For fish, use AGE LU‑SW‑BIO raw CSV (`data/raw/lu-sw-bio-fish.csv`) for stations L108030A03 and L100011A12A.
