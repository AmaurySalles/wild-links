"""Clip LIS-L 2024 land cover to the Luxembourg City box and report classes per Habitat.

Reads the official LIS-L GDB straight out of the remote zip on data.public.lu (GDAL
/vsizip//vsicurl/ range requests, ~80 s, no 2.4 GB download). Do not use the INSPIRE
GML/WFS for 2024: it drops every feature with holes or several parts (see
docs/research/land-cover-biomes.md).

Usage:
    python scripts/landcover_city.py data/sources/landcover
Writes (gitignored, too big for git):
    lisl-lc2024-luxcity.gpkg          clipped polygons, column lc_code
    lisl-lc2024-luxcity-biomes.geojson biome-dissolved, simplified, WGS84
"""

import sys
from pathlib import Path

import geopandas as gpd
import pyogrio
from shapely.geometry import box

GDB = (
    "/vsizip//vsicurl/https://download.data.public.lu/resources/lis-l-land-cover-2018-2021-2024/"
    "20261117-092119/landcover-vector-2018-2021-2024-gdb.zip/"
    "LandCover_vector_2018_2021_2024_gdb/LandCover_Luxembourg_2018_2021_2024.gdb"
)
LAYER = "LandCover_Luxembourg_status_2024"
CLASS_FIELD = "LC2024"
TRAIL = Path("data/trail/trail-stops-v1.geojson")
CITY_BOX_WGS84 = (6.07, 49.57, 6.19, 49.65)
CRS_LUREF = "EPSG:2169"
BUFFER_M = 100
MIN_PART_M2 = 500
SIMPLIFY_M = 6.0

CLASS_NAMES: dict[int, str] = {
    10: "Buildings",
    20: "Other constructed areas",
    30: "Bare soil",
    60: "Water",
    70: "Trees",
    80: "Bushes",
    91: "Permanent herbaceous vegetation",
    92: "Seasonal herbaceous vegetation",
    93: "Vineyards",
}
BIOME_BY_CLASS: dict[int, str] = {
    60: "River & ponds",
    70: "Woods & bushes",
    80: "Woods & bushes",
    91: "Meadows & parks",
    92: "Fields & vineyards",
    93: "Fields & vineyards",
    10: "Town & stone",
    20: "Town & stone",
    30: "Town & stone",
}


def fetch_city_landcover() -> gpd.GeoDataFrame:
    """Read the city box from the remote GDB and clip it exactly to the box."""
    city = gpd.GeoSeries([box(*CITY_BOX_WGS84)], crs="EPSG:4326").to_crs(CRS_LUREF)
    gdf = pyogrio.read_dataframe(GDB, layer=LAYER, bbox=tuple(city.total_bounds), columns=[CLASS_FIELD])
    gdf = gdf.rename(columns={CLASS_FIELD: "lc_code"}).to_crs(CRS_LUREF)
    gdf["lc_code"] = gdf["lc_code"].astype(int)
    return gpd.clip(gdf, city.iloc[0])


def shares(gdf: gpd.GeoDataFrame, key: str) -> str:
    """Format area shares (>= 3 %) of `key` as 'label NN%, ...'."""
    pct = (gdf.area.groupby(gdf[key]).sum() / gdf.area.sum() * 100).sort_values(ascending=False)
    return ", ".join(f"{label} {p:.0f}%" for label, p in pct.items() if p >= 3)


def report(lc: gpd.GeoDataFrame) -> None:
    lc = lc.assign(biome=lc.lc_code.map(BIOME_BY_CLASS), area_ha=lc.area / 10_000)
    total_ha = lc.area_ha.sum()
    print(f"covered {total_ha:,.1f} ha\n\n| code | class | ha | % | Biome |\n|---|---|---|---|---|")
    for code, ha in lc.groupby("lc_code").area_ha.sum().sort_values(ascending=False).items():
        print(f"| {code} | {CLASS_NAMES[code]} | {ha:,.1f} | {100 * ha / total_ha:.1f} | {BIOME_BY_CLASS[code]} |")

    stops = gpd.read_file(TRAIL)
    stops = stops[stops.geometry.geom_type == "Point"].to_crs(CRS_LUREF)
    water = lc[lc.lc_code == 60].union_all()
    print("\n| stop | name | class at point | classes within 100 m | Biomes within 100 m | water dist m |")
    for _, stop in stops.iterrows():
        at_point = lc[lc.contains(stop.geometry)].lc_code.tolist()
        ring = gpd.clip(lc, stop.geometry.buffer(BUFFER_M))
        point_txt = ", ".join(f"{c} {CLASS_NAMES[c]}" for c in at_point) or "none"
        print(f"| {stop.stop} | {stop['name']} | {point_txt} | {shares(ring, 'lc_code')} | "
              f"{shares(ring, 'biome')} | {stop.geometry.distance(water):.0f} |")


def write_biomes(lc: gpd.GeoDataFrame, path: Path) -> None:
    lc = lc[lc.area >= MIN_PART_M2].assign(biome=lambda d: d.lc_code.map(BIOME_BY_CLASS))
    biomes = lc.dissolve(by="biome", as_index=False)[["biome", "geometry"]]
    biomes["geometry"] = biomes.geometry.simplify(SIMPLIFY_M).make_valid()
    biomes["area_ha"] = (biomes.area / 10_000).round(1)
    biomes.to_crs("EPSG:4326").to_file(path, driver="GeoJSON", COORDINATE_PRECISION=5)


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    lc = fetch_city_landcover()
    lc.to_file(out_dir / "lisl-lc2024-luxcity.gpkg", driver="GPKG")
    report(lc)
    write_biomes(lc, out_dir / "lisl-lc2024-luxcity-biomes.geojson")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
