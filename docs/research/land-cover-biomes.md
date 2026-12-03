# Land-cover classes as Biomes for Luxembourg City

Resolves #16. Probed 2026-12-03. City box: lon 6.07–6.19, lat 49.57–49.65 (7,717 ha).

## TL;DR

- **Use LIS-L Land Cover 2024**, from the **non-INSPIRE GDB** (`LandCover_Luxembourg_status_2024`), not the INSPIRE GML/WFS. It has 9 classes, 0.1–0.2 m orthophoto + LiDAR, 91 % overall accuracy and a CC0 licence.
- **Do not use the INSPIRE 2024 GML or WFS.** They drop every polygon that has holes or several parts. In the city box that is **37 % of the area**: almost all roads, squares and big tree stands. Place Guillaume II has no land cover at all there. The 2021 WFS layer is complete.
- **Cheapest working route:** read the GDB straight out of the remote zip with GDAL `/vsizip//vsicurl/` and a bbox filter. It takes about 80 s and needs no 2.4 GB download. Script: `scripts/landcover_city.py`.
- **Proposed Biomes (5):** River & ponds, Woods & bushes, Meadows & parks, Fields & vineyards, Town & stone.
- Using the dominant Biome within 100 m, **4 Habitats change** from the placeholder: 2 Stadtpark, 7 Pétrusse lawns, 8 Pétrusse St-Quirin, 10 Naturmusée. The **Pétrusse is not mapped as water** anywhere near stops 7 and 8.

## 1. Which dataset

| Dataset | Date | Resolution / MMU | Classes | Licence | Verdict |
|---|---|---|---|---|---|
| **LIS-L LC 2024** (Environment + Spatial Planning ministries. INSPIRE publisher ACT) | status 2024. Orthophoto 2023 + LiDAR 2024 + Sentinel-2 NDVI 2024 | segments from 0.1–0.2 m orthophotos. Building MMU 20 m² | 9 (below) | CC0 | **Use (GDB)** |
| LIS-L LC 2021 | status 2021 | same | same 9 | CC0 | Fallback. Its INSPIRE WFS is complete (holes and multipolygons kept) |
| LIS-L LC 2018 | status 2018 | same | same 9 | CC0 | Older |
| Copernicus Urban Atlas 2021 | 2021 | MMU 0.25 ha urban / 1 ha rural | 19 urban + 10 rural (land *use*, e.g. "green urban areas") | Copernicus free & open | Too coarse for 10 small stops. Mixes use with cover |
| CLC+ Backbone 2023 | Oct 2022–Mar 2024 | 10 m raster | 11 | Copernicus free & open | Coarser than LIS-L, no advantage here |

LIS-L class nomenclature (identical 2018/2021/2024; doc Annex):

| Code | Class | Definition (short) |
|---|---|---|
| 10 | Buildings | Roofed construction, MMU 20 m² |
| 20 | Other constructed areas | Roads, pavements, squares, parking, tracks, pools |
| 30 | Bare soil | Permanently unvegetated (<10 %), incl. sand, playgrounds |
| 60 | Water | Open running or standing water |
| 70 | Trees | Woody, > 5 m (LiDAR), single trees to forest, orchards |
| 80 | Bushes | Woody 0.5–5 m, young trees |
| 91 | Permanent herbaceous vegetation | Grassland, pasture, **parks, lawns, gardens' lawns**, sports fields, road verges |
| 92 | Seasonal herbaceous vegetation | Arable crops (cereals, maize) |
| 93 | Vineyards | Vines |

Validation for 2024: 91.44 % overall accuracy. Bushes (80.6 % user's) and bare soil (82.1 %) are the weakest. Trees and bushes are mostly confused with each other.

Sources:
- LIS-L LC 2018/2021/2024 dataset (GDB, raster, GML, legend, doc), CC0: https://data.public.lu/en/datasets/lis-l-land-cover-2018-2021-2024/
- Documentation "High-resolution Land Cover Map 2024", I1.0, 12.02.26: https://download.data.public.lu/resources/lis-l-land-cover-2018-2021-2024/20260219-132124/landcover-2018-2021-2024-documentation.pdf. Classes p. 9 and Annex pp. 19–21, national areas Table 2, accuracy Table 5, inputs Table 1.
- Legend (lyrx with codes and colours): https://download.data.public.lu/resources/lis-l-land-cover-2018-2021-2024/20260219-132314/landcover-legend.zip
- INSPIRE 2024 dataset (per-canton GML), CC0: https://data.public.lu/en/datasets/inspire-annex-ii-theme-land-cover-landcoversurfaces-land-information-system-for-luxembourg-lis-l-2024/. Metadata: https://catalog.inspire.geoportail.lu/geonetwork/srv/api/records/3e34c16e-f062-4843-b5bf-efc5370c6bd4
- Urban Atlas 2021 (EEA catalogue): https://sdi.eea.europa.eu/catalogue/srv/api/records/05ae1ee1-e550-4e66-b74d-4926322d981a
- CLC+ Backbone 2023 PUM: https://library.land.copernicus.eu/products/CLCplus_Backbone_2023_PUM_v1.html

## 2. Getting only the city box: tested requests

**Working, complete (recommended): remote GDB with a bbox filter.** pyogrio uses GDAL 3.12 and reads only the byte ranges it needs from the 2.4 GB zip. It returned 202,245 features in 76 s.

```python
import pyogrio
GDB = ("/vsizip//vsicurl/https://download.data.public.lu/resources/lis-l-land-cover-2018-2021-2024/"
       "20261117-092119/landcover-vector-2018-2021-2024-gdb.zip/"
       "LandCover_vector_2018_2021_2024_gdb/LandCover_Luxembourg_2018_2021_2024.gdb")
gdf = pyogrio.read_dataframe(GDB, layer="LandCover_Luxembourg_status_2024",
                             bbox=(xmin, ymin, xmax, ymax),  # EPSG:2169 (LUREF)
                             columns=["LC2024"])
```

Layers: `LandCover_Luxembourg_status_2024|2021|2018`, `..._changes_2021_2024`, `..._changes_2018_2021`, `..._2018_2021_2024_mother`, `Luxembourg_communes_100`. The fields of the 2024 layer are `LC2024, COMMUNE, CANTON, DISTRICT, LAU2`. It holds 3,445,604 multipolygons nationally, in EPSG:2169.

To reproduce, run `python -I scripts/landcover_city.py data/sources/landcover`. Outputs are gitignored:
- `data/sources/landcover/lisl-lc2024-luxcity.gpkg`: clipped polygons, `lc_code`. About 830 MB.
- `data/sources/landcover/lisl-lc2024-luxcity-biomes.geojson`: Biome-dissolved, parts ≥ 500 m², simplified 6 m, WGS84. About 9 MB, too big for git.

**Working but INCOMPLETE for 2024: INSPIRE WFS** (GeoServer, `https://wms.inspire.geoportail.lu/geoserver/lc/wfs`, WFS 2.0.0)
- `?service=WFS&request=GetCapabilities` lists `lc:LC.LISL-LandCover2024`, `…2021`, `…2018`, `lc:LC.LandCoverSurfaces-Corine2006/2012` and the LPIS EFA layers.
- Count in the box: `&request=GetFeature&typeNames=lc:LC.LISL-LandCover2024&resultType=hits&bbox=49.57,6.07,49.65,6.19,urn:ogc:def:crs:EPSG::4326` gives 215,445 (2021: 211,157. 2018: 209,948).
- Data: add `&srsName=EPSG:2169&outputFormat=application/json&propertyName=landcoverobservation_class_xlink_href,geometry&sortBy=inspireid_identifier_localid&count=20000&startIndex=N`. Each page is about 9 MB gzipped and takes about 30 s. **Parallel requests caused 502/504 errors, so fetch sequentially.**
- Point lookup (cheap): a tiny bbox around the point, e.g. `bbox=49.61299,6.14359,49.61301,6.14361,urn:ogc:def:crs:EPSG::4326`, returns `…/LandCoverClassValue/60` at stop 5. This matches on envelopes, so test containment client-side.
- Class filter: `&cql_filter=landcoverobservation_class_xlink_href='http://inspire.ec.europa.eu/codelist/LandCoverClassValue/20'` works.
- The WMS has no class legend or styling (single white rule) and `GetFeatureInfo` returned nothing, so it is useless for classes.

**Defect in INSPIRE 2024 (GML and WFS):** in all 469,124 units of `lc.lisl-landcover2024-luxembourg.gml.gz` there are no `gml:interior` rings and only one patch per surface. The WFS returns plain Polygons only. The GDB has 3,445,604 features nationally against 3,443,589 in the WFS. The roughly 2,000 missing features are the big holed or multipart ones. Clipped to the city box, the WFS data covers only 4,847 of 7,717 ha (class 20: 84 ha vs 1,506 ha in the GDB. Trees: 1,406 vs 2,884 ha). The 2021 WFS keeps them: at Place Guillaume II it returns a 1,090 ha class-20 MultiPolygon with 133 parts. Worth reporting to ACT (geoportail).

**Not available:** OGC API Features (`https://features.geoportail.lu/collections`, 784 collections) has no LIS-L land-cover collection.

## 3. Classes in the city box (LIS-L 2024, GDB)

| Code | Class | ha | % | Biome |
|---|---|---|---|---|
| 70 | Trees | 2,884.4 | 37.4 | Woods & bushes |
| 91 | Permanent herbaceous vegetation | 1,549.5 | 20.1 | Meadows & parks |
| 20 | Other constructed areas | 1,506.2 | 19.5 | Town & stone |
| 92 | Seasonal herbaceous vegetation | 781.8 | 10.1 | Fields & vineyards |
| 10 | Buildings | 673.4 | 8.7 | Town & stone |
| 80 | Bushes | 288.6 | 3.7 | Woods & bushes |
| 60 | Water | 27.0 | 0.3 | River & ponds |
| 30 | Bare soil | 6.2 | 0.1 | Town & stone |
| 93 | Vineyards | 0 | 0 | Fields & vineyards |

Biome totals: Woods & bushes 3,173 ha (41.1 %), Town & stone 2,186 ha (28.3 %), Meadows & parks 1,550 ha (20.1 %), Fields & vineyards 782 ha (10.1 %), River & ponds 27 ha (0.3 %).

## 4. Proposed Biomes (class → Biome)

| Biome (kid-friendly) | LIS-L classes | Why |
|---|---|---|
| **River & ponds** | 60 Water | Alzette, Pétrusse, ponds |
| **Woods & bushes** | 70 Trees, 80 Bushes | The LiDAR height split (5 m) is noisy (80.6 % user's accuracy) and kids won't care. Split into "Woods" and "Bushes & hedges" if the Bock or Corniche scrub needs its own animals |
| **Meadows & parks** | 91 Permanent herbaceous | The class itself includes parks, lawns, gardens and sports fields |
| **Fields & vineyards** | 92 Seasonal herbaceous, 93 Vineyards | Farmland at the city edge. No Habitat uses it. Can be dropped from the player-facing list |
| **Town & stone** | 10 Buildings, 20 Other constructed, 30 Bare soil | Walls, roofs, cobbles, rock faces (wall lizard, pipistrelle, swift) |

Notes:
- A garden in LIS-L is split into its trees (70), lawn (91) and house (10). There is no "gardens" class, so "Gardens & trees in town" can't be derived from land cover alone.
- Old placeholders map as follows: water → River & ponds, forest → Woods & bushes, grassland → Meadows & parks, urban → Town & stone.

## 5. Per-Habitat evidence and proposed Biome

The point coordinates are approximate (`spot_is_guess` on stops 3, 4, 7 and 10), and many points fall on a path (class 20). So the Biome should be picked by hand from the 100 m mix, as CONTEXT.md requires ("people choose"). The column "data says" is the dominant Biome within 100 m, ignoring Town & stone when a natural Biome is at least 40 % or the point itself is natural.

| # | Habitat | Placeholder | Class at point | Biomes within 100 m | Nearest water | Data says | Change? |
|---|---|---|---|---|---|---|---|
| 1 | Place Guillaume II | Urban | 20 Other constructed | Town 96 %, Woods 4 % | 332 m | **Town & stone** | same |
| 2 | Stadtpark | Grassland/park | 70 Trees | Woods 60 %, Town 29 %, Meadows 11 % | 212 m | **Woods & bushes** | **changes** |
| 3 | Parc Pescatore | Forest | 70 Trees | Woods 60 %, Town 30 %, Meadows 10 % | 145 m | **Woods & bushes** | same |
| 4 | Dräi Eechelen woods | Forest | 70 Trees | Town 45 %, Woods 44 %, Meadows 12 % | 350 m | **Woods & bushes** (point in trees) | same |
| 5 | Alzette in Clausen | River | 60 Water | Town 70 %, River 16 %, Woods 14 % | 0 m | **River & ponds** | same |
| 6 | Corniche / Bock | Urban | 20 Other constructed | Town 42 %, Woods 39 %, Meadows 11 %, River 7 % | 53 m | **Town & stone** (borderline Woods) | same |
| 7 | Pétrusse lawns below Pont Adolphe | Grassland | 20 Other constructed | Woods 51 %, Town 33 %, Meadows 17 % | 281 m | **Woods & bushes**. Meadow is 1 m away | **changes** (or move the point onto the lawn) |
| 8 | Pétrusse at St-Quirin | River | 20 Other constructed | Town 55 %, Woods 33 %, Meadows 12 % (no water) | **184 m** | **Woods & bushes** | **changes**. River not supported by LIS-L |
| 9 | Rumm / Bisserweg walls | Urban | 10 Buildings | Town 60 %, Woods 21 %, River 10 %, Meadows 8 % | 64 m | **Town & stone** | same |
| 10 | Naturmusée, Grund | River | 20 Other constructed | Town 63 %, Woods 26 %, River 7 % | 43 m | **Town & stone** (River if the point moves about 40 m to the Alzette) | **changes** |

Class shares within 100 m (codes):
1: 20 55 %, 10 41 %, 70 4 %.
2: 70 58 %, 20 17 %, 10 12 %, 91 11 %.
3: 70 57 %, 20 22 %, 91 10 %, 10 8 %.
4: 70 42 %, 20 33 %, 91 12 %, 10 11 %.
5: 20 36 %, 10 33 %, 60 16 %, 70 13 %.
6: 20 35 %, 70 28 %, 80 11 %, 91 11 %, 10 8 %, 60 7 %.
7: 70 50 %, 20 32 %, 91 17 %.
8: 20 49 %, 70 29 %, 91 12 %, 10 6 %, 80 4 %.
9: 20 36 %, 10 23 %, 70 17 %, 60 10 %, 91 8 %, 80 4 %.
10: 20 33 %, 10 31 %, 70 19 %, 60 7 %, 80 7 %.

## 6. Gaps and caveats

- **The Pétrusse is invisible as water** near stops 7 and 8: the nearest class-60 polygon is 184 m and 281 m away. It is a narrow, canalised stream under the tree canopy, so its pixels read as trees or paths. To keep St-Quirin as "River & ponds", justify it by hand with a water-network layer (e.g. AGE watercourses) and say so in the evidence.
- **The INSPIRE 2024 GML/WFS is defective** (section 2). Anyone using the per-canton GML (389 MB `.gml.gz`) gets roads and squares missing.
- **The 2024 map uses 2023 imagery** for changes that don't involve height. New 2024 roads are missing (doc §7).
- The **point location dominates** the result. Paths are class 20, so a stop on a riverside path reads as "Town". Fix the coordinates (`spot_is_guess`) before the final Biome call.
- **Biome ≠ animal range.** GBIF records should be crossed with the Biome polygons (biomes GeoJSON) rather than with the 100 m rings. The polygons are clipped to the box only.
- No gardens class, no wall or rock class: rock faces (Bock) fall into 20/30/70/80.

## Open questions

- 5 Biomes, or split Woods / Bushes (6)?
- Show Fields & vineyards to players? No Habitat uses it.
- St-Quirin: keep River by hand (with a watercourse layer), or re-label it Woods & bushes?
- Move points 7 and 10 a few tens of metres to the lawn or the river?
- Report the INSPIRE 2024 defect to ACT?
