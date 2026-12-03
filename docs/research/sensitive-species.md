# Sensitive-species lists for Luxembourg, and a test of the heuristic

Probed 2026-12-03 through the public APIs of GBIF (`api.gbif.org/v1`) and ChecklistBank (`api.checklistbank.org`). Resolves #6.

## TL;DR

- **EU annexes:** machine-readable and CC0. The EEA publishes Habitats Directive Annex II and IV and Birds Directive Annex I as ChecklistBank datasets. They are not on GBIF, so names must be matched to GBIF keys yourself.
- **Luxembourg red lists:** machine-readable and CC0 for **breeding birds (2019), Odonata (2006), Orthoptera (2003) and Amphibia (2003)**. The status is in `distribution.threatStatus` of the GBIF checklist. The bats (2002) and reptiles (2018) checklists **carry no threat status**. There is no machine-readable LU red list for other mammals, fish or butterflies.
- **"Already generalised by provider" does not work as a species-level signal.** MNHNL/Recorder-Lux data never sets `dataGeneralizations` or `informationWithheld`. For example, the Annex II Bechstein's bat is published at 5-decimal coordinates. Only iNaturalist and Observation.org set these fields, and often only because the observer asked. In the sample, 18 of 70 common species, such as honey bee, Red Admiral and Asian Hornet, have at least 1 generalised record.
- **Annex matching has traps.** Birds Annex I lists island subspecies of Chaffinch, Wren, Coal Tit, Bullfinch and others. A naive name-prefix match flags 7 common garden birds. Annex IV lists *all* bats and *all* dormice (except two) as whole groups.
- **Sample result:** with the tweaks below, 4 of the top 70 animals in Luxembourg City are sensitive: Common Pipistrelle, Wall Lizard, Common Crane and Kingfisher. A further 20 LU-red-listed (VU/EN/CR) birds and amphibians are recorded in the city but are not in the top 70. The draft heuristic as literally written flags 28 of 70.

## 1. Sources

| Source | What | URL | Format / access | Licence |
|---|---|---|---|---|
| EEA: Habitats Directive Annex II | 1,072 names (species, subspecies, a few genera) | [checklistbank.org/dataset/314298](https://www.checklistbank.org/dataset/314298) | CLB API `GET https://api.checklistbank.org/dataset/314298/nameusage/search?limit=1000&offset=N` | CC0 |
| EEA: Habitats Directive Annex IV | 1,127 names; v1.0, issued 2026-01-27 | [checklistbank.org/dataset/314304](https://www.checklistbank.org/dataset/314304) | same, dataset `314304` | CC0 |
| EEA: Birds Directive Annex I | 274 names | [checklistbank.org/dataset/314945](https://www.checklistbank.org/dataset/314945) | same, dataset `314945` | CC0 |
| EEA: Art. 17 / Art. 12 reporting checklists 2013–2018 | species reported per Member State | CLB `207733` (HD Art. 17), `207732` (BD Art. 12), `314822` (all names used under the directives) | CLB API | CC0 |
| MNHNL: Red list of breeding birds 2019 | 87 species, `threatStatus` on 80 | [gbif.org/dataset/3e1c76e4-34c5-4c63-bb75-0b686ec0de09](https://www.gbif.org/dataset/3e1c76e4-34c5-4c63-bb75-0b686ec0de09), DOI 10.15468/wncvb4, IPT `ipt.mnhn.lu/ipt/archive.do?r=breedingbirds_2019` | GBIF species API / DwC-A | CC0 |
| MNHNL: Red list of Odonata 2006 | 62 species, `threatStatus` on 56 | [gbif.org/dataset/3b66b40e-16bc-41e7-a12a-73eeec006720](https://www.gbif.org/dataset/3b66b40e-16bc-41e7-a12a-73eeec006720) | same | CC0 |
| MNHNL: Red list of Orthoptera 2003 | 49 species, `threatStatus` on 41 | [gbif.org/dataset/5e59b985-2924-496d-a509-f0e29982dfad](https://www.gbif.org/dataset/5e59b985-2924-496d-a509-f0e29982dfad) | same | CC0 |
| MNHNL: Checklist of Amphibia 2003 | 14 species, `threatStatus` on 11 | [gbif.org/dataset/ee21b5af-548b-4bb3-b715-de602a2f2b8c](https://www.gbif.org/dataset/ee21b5af-548b-4bb3-b715-de602a2f2b8c) | same | CC0 |
| MNHNL: Checklist of bats 2002 | 19 species, **no `threatStatus`** | [gbif.org/dataset/63b44d28-d6d1-4993-be93-8ba1c98476d1](https://www.gbif.org/dataset/63b44d28-d6d1-4993-be93-8ba1c98476d1) | same | CC0 |
| MNHNL: Atlas of reptiles 2018 | 6 species, **no `threatStatus`** | [gbif.org/dataset/c2022eff-bb19-43d2-addd-10658b3d95fd](https://www.gbif.org/dataset/c2022eff-bb19-43d2-addd-10658b3d95fd) | same | CC0 |
| MNHNL: plant/moss red lists | Vascular plants 2025, Bryophyta 2003/2008, Lycopodiaceae 2019 | GBIF datasets `4fcc8f8f…`, `df494018…`, `c3148049…`, `6f970798…` | same | CC0 (not animals, out of scope) |
| GBIF: IUCN global category | one category per backbone key | `GET https://api.gbif.org/v1/species/{key}/iucnRedListCategory` → `{"category":"NEAR_THREATENED","code":"NT",...}` | JSON | IUCN terms (via GBIF) |
| GBIF occurrences | `dataGeneralizations`, `informationWithheld`, `coordinateUncertaintyInMeters` per record | `GET https://api.gbif.org/v1/occurrence/search?...` | JSON; there is no search filter on the generalisation fields, so they must be read per record | per dataset |

The full MNHNL checklist list comes from `GET https://api.gbif.org/v1/dataset/search?publishingOrg=75642970-f855-11dd-8235-b8a03c50a862&type=CHECKLIST`, which returns 27 datasets, all CC0. Other animal checklists, such as bees 2021, macro-Lepidoptera, Cerambycidae and ants, have **no** `threatStatus`.

Other sources found but not used:
- The Ukrainian NGO "List of representatives … Annex II/IV/V" datasets on GBIF (`2f845607…`, `d1baf4e0…`, `2bc74eff…`) list only species present in Ukraine. Do not use them for Luxembourg.
- The EUNIS Biodiversity Database on GBIF (`1bd42c2b…`) has no licence stated. It was not probed further.

### Field details (verified)

- **LU threat status.** It lives in the checklist's own name usage, not on the backbone key. To get it from a backbone key:
  1. `GET /v1/species/{backboneKey}/related?datasetKey=<redListDataset>` returns the checklist usage, e.g. Milvus milvus 5229168 → 202925714.
  2. `GET /v1/species/{usageKey}/distributions` then has `results[].threatStatus` (an IUCN-style enum: `CRITICALLY_ENDANGERED`, `ENDANGERED`, `VULNERABLE`, `NEAR_THREATENED`, `LEAST_CONCERN`, `REGIONALLY_EXTINCT`, `EXTINCT`, `DATA_DEFICIENT`, `NOT_EVALUATED`), plus `source` (the citation) and `remarks`. For birds, `remarks` holds the population estimate.
- **Bird red list scope.** It is the **breeding** population. Passage migrants and winter visitors recorded in the city, such as Yellow Wagtail (EN) and Lapwing (CR), inherit the breeding status.
- **Annex group listings.** In the CLB annex trees, the whole-group listings are higher-rank leaf nodes. Annex IV has `Microchiroptera` (all bats), `Cetacea`, `Gliridae` (the directive excludes *Glis glis* and *Eliomys quercinus*), `Agamidae` and `Chamaeleontidae`. The GBIF backbone has no `Microchiroptera`, so map it to order `Chiroptera`. Some families, such as Paridae, Troglodytidae, Certhiidae and Cervidae, are flagged `no species included` but only *hold subspecies*, so they are not group listings.
- **Old names in the annexes.** Examples are *Triturus vulgaris ampelensis* and *Parus ater cypriotes*. Match annex names to GBIF keys with `GET /v1/species/match?name=…&strict=true`, or compare against `GET /v1/species/{key}/synonyms`.
- **Generalisation values seen in LU** (first 3,000 animal records in the city box, plus 600-record samples of sensitive taxa):
  - Observation.org: `dataGeneralizations = "WGS84 coordinates generalized with formula: coord = floor(coord * 100) / 100"`.
  - iNaturalist: `informationWithheld = "Coordinate uncertainty increased to ~26 km to protect threatened taxon"` or `"… at the request of the observer"`.
  - MNHNL Recorder-Lux datasets: **never** set. Example: 592 of 600 Bechstein's bat records since 2015 have no uncertainty and exact-looking coordinates, mostly from "Data from agreements and authorisations" (MNHNL, dataset `72b86294…`).
  - Wildcat is the one taxon where uncertainty of 1,000 m or more dominates (570/600), because the source uses grid squares rather than explicit generalisation.

## 2. Recommended implementation

Build a **static lookup at build time** (the 10 Stops × ~5 hand-picked animals is about 50 keys). Do not query at runtime.

```python
from enum import Enum

class SensitivityReason(Enum):
    HD_ANNEX_II = "hd_ii"; HD_ANNEX_IV = "hd_iv"; BD_ANNEX_I = "bd_i"
    LU_RED_LIST = "lu_rl"   # CR/EN/VU

LU_RED_LISTS = {  # GBIF checklist datasetKey -> taxon group
    "3e1c76e4-34c5-4c63-bb75-0b686ec0de09": "breeding birds 2019",
    "3b66b40e-16bc-41e7-a12a-73eeec006720": "Odonata 2006",
    "5e59b985-2924-496d-a509-f0e29982dfad": "Orthoptera 2003",
    "ee21b5af-548b-4bb3-b715-de602a2f2b8c": "Amphibia 2003",
}
ANNEX_DATASETS = {SensitivityReason.HD_ANNEX_II: 314298,
                  SensitivityReason.HD_ANNEX_IV: 314304,
                  SensitivityReason.BD_ANNEX_I: 314945}
# whole-group listings (Annex IV): GBIF rank name -> exceptions
ANNEX_IV_GROUPS = {"Chiroptera": set(), "Gliridae": {"Glis glis", "Eliomys quercinus"}, "Cetacea": set()}
```

1. **Annex sets** (once). For each CLB dataset, page `nameusage/search?limit=1000`. Keep `rank == "species"` only, and **ignore subspecies/infraspecific entries**: they are island/regional forms such as the Azores Bullfinch or the Cyprus Coal Tit. Resolve each name with `GET /v1/species/match?name=<name>&strict=true` to an accepted backbone key, which gives a `set[int]` per annex.
2. **LU red list** (per GBIF key `k`). For each dataset in `LU_RED_LISTS`:
   - call `GET /v1/species/{k}/related?datasetKey=<ds>`;
   - if there is a hit, call `GET /v1/species/{hit.key}/distributions`;
   - read `threatStatus ∈ {CRITICALLY_ENDANGERED, ENDANGERED, VULNERABLE}`.
3. **Group rule.** From `GET /v1/species/{k}`, if `order`/`family` is in `ANNEX_IV_GROUPS` and `canonicalName` is not in the exceptions, add `HD_ANNEX_IV`.
4. **City record count** for the exclusion rule:
   `GET /v1/occurrence/search?taxonKey={k}&decimalLatitude=49.57,49.65&decimalLongitude=6.07,6.19&year=2015,2026&limit=0` → `count`.
5. `sensitive = bool(reasons)`. `excluded = lu_status in {CR, EN} and city_count < 5`.
6. Write `data/sensitive_species.csv` with columns `gbifKey, scientificName, reasons, luStatus, cityCount2015, excluded`. Commit it so the app reads a file, not the APIs.

The scripts used to produce the numbers here (`annex.py`, `redlist.py`, `sample.py`) were throwaway. The steps above restate them.

## 3. Sample: top 70 animal species, Luxembourg City box, 2015–2026

Query: `occurrence/search?decimalLatitude=49.57,49.65&decimalLongitude=6.07,6.19&kingdomKey=1&year=2015,2026&facet=speciesKey&facetLimit=70`. This gives 55,677 animal records.

How to read the columns:
- **Draft flag:** the CONTEXT.md heuristic read literally. A species is flagged if any annex entry matches by name prefix (including subspecies), or it has LU CR/EN/VU, or it has at least 1 generalised record in a sample of up to 300.
- **Recommended:** the tweaked rule in §4.
- **Generalised:** records with `dataGeneralizations` or `informationWithheld` set, out of up to 300 sampled.
- **LU red list:** only the bird, Odonata, Orthoptera and Amphibia lists carry a status, so "–" means not listed or no machine-readable list.

| # | Species | English | Recs | LU red list | IUCN global | EU annex | Generalised (of sampled) | Draft flag | Recommended |
|---|---|---|---:|---|---|---|---|---|---|
| 1 | *Turdus merula* | Blackbird | 2270 | – | LC | – | 0/300 |  |  |
| 2 | *Parus major* | Great Tit | 2011 | – | LC | – | 0/300 |  |  |
| 3 | *Cyanistes caeruleus* | Blue Tit | 1761 | – | LC | – | 0/300 |  |  |
| 4 | *Erithacus rubecula* | European Robin | 1723 | – | LC | – | 0/300 |  |  |
| 5 | *Columba palumbus* | Common Wood Pigeon | 1475 | – | LC | (BD-I ssp. only) | 0/300 | yes |  |
| 6 | *Anas platyrhynchos* | Mallard | 1437 | – | LC | – | 0/300 |  |  |
| 7 | *Corvus corone* | Carrion Crow | 1427 | – | LC | – | 0/300 |  |  |
| 8 | *Fringilla coelebs* | Common Chaffinch | 1395 | – | LC | (BD-I ssp. only) | 0/300 | yes |  |
| 9 | *Troglodytes troglodytes* | Eurasian Wren | 1256 | – | LC | (BD-I ssp. only) | 0/300 | yes |  |
| 10 | *Gallinula chloropus* | Common Moorhen | 1148 | – | LC | – | 0/300 |  |  |
| 11 | *Ardea cinerea* | Gray Heron | 1127 | NT | LC | – | 1/300 | yes |  |
| 12 | *Pica pica* | Black-billed Magpie | 989 | – | LC | – | 0/300 |  |  |
| 13 | *Columba livia* | Feral Pigeon | 985 | – | LC | – | 0/300 |  |  |
| 14 | *Phylloscopus collybita* | Chiffchaff | 835 | – | LC | – | 0/300 |  |  |
| 15 | *Passer domesticus* | Common House Sparrow | 790 | NT | LC | – | 0/300 |  |  |
| 16 | *Sciurus vulgaris* | Red Squirrel | 764 | – | LC | – | 3/300 | yes |  |
| 17 | *Sturnus vulgaris* | Common Starling | 732 | – | LC | – | 0/300 |  |  |
| 18 | *Sylvia atricapilla* | Blackcap | 728 | – | LC | – | 0/300 |  |  |
| 19 | *Picus viridis* | Eurasian Green Woodpecker | 712 | – | LC | – | 0/300 |  |  |
| 20 | *Motacilla cinerea* | Grey Wagtail | 690 | – | LC | – | 0/300 |  |  |
| 21 | *Pipistrellus pipistrellus* | Common Pipistrelle | 682 | – | LC | HD-IV (all Chiroptera) | 0/300 | yes | **yes** |
| 22 | *Phoenicurus ochruros* | Black Redstart | 679 | – | LC | – | 0/300 |  |  |
| 23 | *Dendrocopos major* | Great Spotted Woodpecker | 652 | – | LC | (BD-I ssp. only) | 0/300 | yes |  |
| 24 | *Falco tinnunculus* | Common Kestrel | 650 | – | LC | – | 1/300 | yes |  |
| 25 | *Sitta europaea* | Common Nuthatch | 629 | – | LC | – | 0/300 |  |  |
| 26 | *Podarcis muralis* | Common Wall Lizard | 620 | – | LC | HD-IV | 1/300 | yes | **yes** |
| 27 | *Chloris chloris* | Common Greenfinch | 618 | – | LC | – | 0/300 |  |  |
| 28 | *Buteo buteo* | Common Buzzard | 479 | – | LC | – | 0/300 |  |  |
| 29 | *Grus grus* | Common Crane | 446 | – | LC | BD-I | 3/300 | yes | **yes** |
| 30 | *Garrulus glandarius* | Eurasian Jay | 445 | – | LC | – | 0/300 |  |  |
| 31 | *Pyrrhula pyrrhula* | Eurasian Bullfinch | 424 | – | LC | (BD-I ssp. only) | 0/300 | yes |  |
| 32 | *Corvus frugilegus* | Rook | 397 | – | LC | – | 1/300 | yes |  |
| 33 | *Apis mellifera* | Western Honey Bee | 389 | – | NE | – | 8/300 | yes |  |
| 34 | *Apus apus* | Common Swift | 377 | NT | LC | – | 0/300 |  |  |
| 35 | *Coloeus monedula* | Common Jackdaw | 374 | – | NE | – | 0/300 |  |  |
| 36 | *Phalacrocorax carbo* | Great Cormorant | 351 | – | LC | – | 0/300 |  |  |
| 37 | *Alcedo atthis* | Common Kingfisher | 345 | NT | LC | BD-I | 0/300 | yes | **yes** |
| 38 | *Streptopelia decaocto* | Collared Dove | 335 | – | LC | – | 1/300 | yes |  |
| 39 | *Serinus serinus* | European Serin | 333 | NT | LC | – | 1/300 | yes |  |
| 40 | *Aglais io* | European Peacock Butterfly | 324 | – | NE | – | 6/300 | yes |  |
| 41 | *Alopochen aegyptiaca* | Egyptian Goose | 322 | NE | LC | – | 0/300 |  |  |
| 42 | *Pyrrhocoris apterus* | European Firebug | 321 | – | NE | – | 1/300 | yes |  |
| 43 | *Capreolus capreolus* | Roe Deer | 321 | – | LC | – | 0/300 |  |  |
| 44 | *Vanessa atalanta* | Red Admiral | 311 | – | LC | – | 3/300 | yes |  |
| 45 | *Coccothraustes coccothraustes* | Hawfinch | 310 | – | LC | – | 1/300 | yes |  |
| 46 | *Poecile palustris* | Marsh Tit | 300 | – | LC | – | 0/300 |  |  |
| 47 | *Certhia brachydactyla* | Short-toed Treecreeper | 281 | – | LC | (BD-I ssp. only) | 0/281 | yes |  |
| 48 | *Turdus philomelos* | Song Thrush | 277 | – | LC | – | 0/277 |  |  |
| 49 | *Harmonia axyridis* | Harlequin Ladybird | 267 | – | NE | – | 1/267 | yes |  |
| 50 | *Vespa velutina* | Asian Hornet | 258 | – | NE | – | 1/259 | yes |  |
| 51 | *Macroglossum stellatarum* | Humming-Bird Hawk-Moth | 231 | – | NE | – | 0/232 |  |  |
| 52 | *Prunella modularis* | Dunnock | 227 | – | LC | – | 0/227 |  |  |
| 53 | *Coccinella septempunctata* | 7-spot Ladybird | 224 | – | NE | – | 0/226 |  |  |
| 54 | *Carduelis carduelis* | Eurasian Goldfinch | 221 | – | LC | – | 0/221 |  |  |
| 55 | *Vulpes vulpes* | Red Fox | 201 | – | LC | – | 0/203 |  |  |
| 56 | *Cinclus cinclus* | Dipper | 193 | NT | LC | – | 0/193 |  |  |
| 57 | *Aegithalos caudatus* | Long-tailed Tit | 192 | – | LC | – | 0/192 |  |  |
| 58 | *Regulus regulus* | Common Goldcrest | 184 | – | LC | – | 0/184 |  |  |
| 59 | *Gonepteryx rhamni* | Brimstone | 177 | – | NE | – | 0/177 |  |  |
| 60 | *Emberiza citrinella* | Yellowhammer | 176 | NT | LC | – | 0/176 |  |  |
| 61 | *Eristalis tenax* | Drone Fly | 173 | – | NE | – | 2/173 | yes |  |
| 62 | *Cornu aspersum* | Brown garden snail | 169 | – | NE | – | 2/169 | yes |  |
| 63 | *Regulus ignicapilla* | Common Firecrest | 156 | – | LC | – | 0/156 |  |  |
| 64 | *Osmia cornuta* | European Orchard Bee | 153 | – | NE | – | 1/153 | yes |  |
| 65 | *Phoenicurus phoenicurus* | Common Redstart | 151 | NT | LC | – | 0/151 |  |  |
| 66 | *Bombus pascuorum* | Common Carder Bee | 148 | – | NE | – | 1/148 | yes |  |
| 67 | *Erinaceus europaeus* | European Hedgehog | 139 | – | NT | – | 1/139 | yes |  |
| 68 | *Periparus ater* | Coal Tit | 136 | – | LC | (BD-I ssp. only) | 0/136 | yes |  |
| 69 | *Procyon lotor* | American Raccoon | 134 | – | LC | – | 0/135 |  |  |
| 70 | *Delichon urbicum* | Common House-Martin | 132 | NT | LC | – | 0/132 |  |  |

Draft flags: 28. Of these, 7 come from subspecies-only Annex I matches and 18 from the "≥1 generalised record" rule alone. Recommended flags: 4.

### Sensitive species recorded in the box but not in the top 70

These are LU red list CR/EN/VU species. The number is records since 2015, from `taxonKey=` with all 41 LU CR/EN/VU keys and `facet=speciesKey`.

| Species | LU status | Records | Annex | Excluded by rule (<5 and CR/EN)? |
|---|---|---:|---|---|
| Red Kite *Milvus milvus* | VU | 125 | BD-I | no |
| Peregrine *Falco peregrinus* | VU | 57 | BD-I | no |
| Skylark *Alauda arvensis* | VU | 37 | – | no |
| Raven *Corvus corax* | VU | 30 | – | no |
| Eagle Owl *Bubo bubo* | VU | 25 | BD-I | no |
| Barn Owl *Tyto alba* | VU | 23 | – | no |
| Black Stork *Ciconia nigra* | VU | 4 | BD-I | no (VU) |
| Red-backed Shrike *Lanius collurio* | VU | 4 | BD-I | no (VU) |
| Yellow Wagtail *Motacilla flava* | EN | 4 | – | **yes** |
| Tree Frog *Hyla arborea* | EN | 3 | HD-IV | **yes** |
| Great Crested Newt *Triturus cristatus* | VU | 2 | HD-II, IV | no (VU) |
| Sedge Warbler *Acrocephalus schoenobaenus* | CR | 2 | – | **yes** |
| Wryneck *Jynx torquilla* | VU | 2 | – | no (VU) |
| Lapwing, Sand Martin, Woodlark, Turtle Dove, Cuckoo, Little Ringed Plover | CR/EN | 1 each | Woodlark BD-I | **yes** |
| Goshawk *Accipiter gentilis* | VU | 1 | – | no (VU) |

Annex membership in this table was checked by exact name against the three CLB annex lists. Hazel Dormouse is not listed by name: it is covered by the Annex IV `Gliridae` group rule.

Global IUCN VU/EN/CR animals in the box (`iucnRedListCategory=VU&…=EN&…=CR`) are: European Rabbit (27 records), Garden Dormouse (17), *Neoascia unifasciata*, Fire Salamander, Turtle Dove and Thick-shelled River Mussel *Unio crassus* (HD-II/IV).

## 4. Does the heuristic hold? Recommended tweaks

Mostly yes. The annexes plus the LU CR/EN/VU lists are the right core. Five changes:

1. **Drop "already generalised in GBIF" as a species-level trigger.**
   - MNHNL never generalises, so the rule misses the species that matter most (bats, wildcat, Black Stork).
   - Observer-requested obscuring on iNaturalist and Observation.org flags 18 common species, including honey bee, Asian Hornet and garden snail.
   - Sensitive species are shown at Biome level anyway, so per-record generalisation has no effect on the UI. If kept, count only iNat `informationWithheld` containing *"to protect threatened taxon"*.
2. **Annex matching: accepted species only, plus explicit group rules.**
   - Ignore subspecies/infraspecific annex entries. Otherwise Chaffinch, Wren, Wood Pigeon, Great Spotted Woodpecker, Bullfinch, Treecreeper and Coal Tit become "Protected".
   - Add the group rules: all Chiroptera (HD-IV), Gliridae except *Glis glis* and *Eliomys quercinus* (HD-IV, which brings in the Hazel Dormouse), and Cetacea.
3. **Do not use global IUCN as a trigger.** European Rabbit is EN globally because it is assessed in its native range, but it is common in Luxembourg. Hedgehog is NT. LU red lists are the right regional signal. Use IUCN only as a note on the card.
4. **Patch the gaps by hand.** There is no machine-readable LU status for mammals other than bats, reptiles, fish, butterflies or bees. The annexes already cover all bats, all LU reptiles that matter (Wall Lizard, Sand Lizard, Smooth Snake) and most amphibians. Keep a short manual override list for anything picked for a card that falls outside these (e.g. wildcat is HD-IV and therefore already covered). The amphibian (2003) and Odonata (2006) red lists are old, so state their year on the card.
5. **Keep the exclusion rule as is.** In the box it removes 9 vagrant or passage species with fewer than 5 records and CR/EN status, such as Yellow Wagtail, Tree Frog and Sedge Warbler. None of them would be hand-picked for a card anyway. Consider widening it to VU with fewer than 5 records: Black Stork, Shrike, Newt, Wryneck and Goshawk each have 1–4 records, mostly one-off sightings.

### Awkward cases

| Case | Why awkward | Suggestion |
|---|---|---|
| Wall Lizard (HD-IV, 620 records) | It is a showcase urban species on the Bock/Corniche walls, and the walls themselves are the "place". | Keep it sensitive at Biome level ("urban"), and name the habitat type ("old sunny walls") without naming the site. |
| Common Pipistrelle (HD-IV via all bats) | It is common and roosts in buildings, but roost disturbance is the real risk. | Keep it sensitive. The label suits it. |
| Common Crane (BD-I, 446 records) | Almost all records are migrating flocks flying over. There is no site to protect. | Treat it as sensitive anyway, since it costs nothing. Or whitelist "flyover-only" species. |
| Kingfisher (BD-I, LU NT) | It sits on the Alzette/Pétrusse, a perfect "water" card. | Keep it sensitive. Biome level is still fine for the card. |
| Red Kite, Peregrine (VU + BD-I) | Peregrines nest on city buildings, so nest sites are sensitive. | Sensitive. |
| House Sparrow, Swift, House Martin, Serin, Grey Heron (LU NT) | Not flagged, because NT is not in the rule. | Fine. Optionally mention "declining" on the card. |
| Bird red list = breeding only | Winter or passage birds inherit their breeding status. | Acceptable, because the exclusion rule handles the rare ones. |

## Unresolved questions

- Flag VU species with fewer than 5 city records too, or only CR/EN?
- Should flyover-only species (Crane) be whitelisted?
- Are newer LU red lists for mammals or reptiles held by MNHNL and not yet published? Ask MNHNL.
- Is a manual override list acceptable for the ~50 card species, instead of full automation?
