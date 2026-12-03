"""LIS-L 2024 land cover over the city box, read from the official GDB inside the remote zip.

GDAL range requests (/vsizip//vsicurl/) read only the box, ~80 s, no 2.4 GB download.
Not the INSPIRE WFS/GML: its 2024 export drops every polygon with holes or several parts
(37 % of the box missing; see docs/research/land-cover-biomes.md).
Class codes are kept raw; the class→Biome grouping belongs to the Biome evidence step.
"""
import geopandas as gpd
import pyogrio
from shapely.geometry import box

from pipeline.config import CITY_BOX, HABITATS_FILE, METRIC_CRS
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot

ZIP_URL = ("https://download.data.public.lu/resources/lis-l-land-cover-2018-2021-2024/"
           "20261117-092119/landcover-vector-2018-2021-2024-gdb.zip")
GDB = f"/vsizip//vsicurl/{ZIP_URL}/LandCover_vector_2018_2021_2024_gdb/LandCover_Luxembourg_2018_2021_2024.gdb"
LAYER = "LandCover_Luxembourg_status_2024"
CLASS_FIELD = "LC2024"
NEIGHBOURHOOD_M = 100


def _read_city_land_cover() -> gpd.GeoDataFrame:
    city = gpd.GeoSeries([box(CITY_BOX.lon_min, CITY_BOX.lat_min, CITY_BOX.lon_max, CITY_BOX.lat_max)],
                         crs=4326).to_crs(METRIC_CRS)
    frame = pyogrio.read_dataframe(GDB, layer=LAYER, bbox=tuple(city.total_bounds), columns=[CLASS_FIELD])
    frame = frame.rename(columns={CLASS_FIELD: "code"}).to_crs(METRIC_CRS)
    frame["code"] = frame["code"].astype(int)
    return gpd.clip(frame, city.iloc[0])


def _class_shares(frame: gpd.GeoDataFrame) -> dict[int, float]:
    areas = frame.area.groupby(frame["code"]).sum().sort_values(ascending=False)
    return {int(code): round(area / areas.sum(), 4) for code, area in areas.items()}


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    land_cover = _read_city_land_cover()
    target = snapshot.directory / "land_cover_city_2024.gpkg"  # ~830 MB, git-ignored via manifest rule
    target.parent.mkdir(parents=True, exist_ok=True)
    land_cover.to_file(target, driver="GPKG")
    snapshot.add_existing(target, ZIP_URL, rows=len(land_cover))

    areas_ha = land_cover.area.groupby(land_cover["code"]).sum() / 10_000
    shares = _class_shares(land_cover)
    snapshot.write_json("class_areas.json", [{"code": code, "area_ha": round(float(areas_ha[code]), 1), "share": share}
                                             for code, share in shares.items()], ZIP_URL)

    habitats = gpd.read_file(HABITATS_FILE)
    habitats = habitats[habitats.geom_type == "Point"].to_crs(METRIC_CRS)
    report = []
    for _, habitat in habitats.iterrows():
        at_point = land_cover[land_cover.contains(habitat.geometry)]["code"].tolist()
        around = gpd.clip(land_cover, habitat.geometry.buffer(NEIGHBOURHOOD_M))
        report.append({"habitat_id": int(habitat["stop"]), "name": habitat["name"],
                       "class_at_point": int(at_point[0]) if at_point else None,
                       f"class_shares_within_{NEIGHBOURHOOD_M}m": _class_shares(around)})
    snapshot.write_json("habitats_land_cover.json", report, ZIP_URL)
