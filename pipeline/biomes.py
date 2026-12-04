"""Biomes over the city box, derived from the land_cover + age_layers snapshots (1 m raster).

1. LIS-L class -> Biome (woods and bushes merged).
2. Paths removed: paved areas narrower than PATH_MAX_WIDTH_M take the nearest surrounding Biome.
3. River: LIS-L water + AGE watercourse lines, buffered RIVER_BANK_M, overrides everything.
"""
import json
import logging
from enum import Enum

import geopandas as gpd
import numpy as np
import rasterio.features
import rasterio.transform
from affine import Affine
from rasterio.transform import from_origin
from scipy import ndimage
from shapely.geometry import box, shape

from pipeline.config import CITY_BOX, HABITATS_FILE, METRIC_CRS, ROOT, SOURCES_DIR

log = logging.getLogger(__name__)

OUT_DIR = ROOT / "data" / "biomes"
LAND_COVER = SOURCES_DIR / "land_cover" / "land_cover_city_2024.gpkg"
WATERCOURSES = SOURCES_DIR / "age_layers" / "masses-deau-de-surface-2021-cours-deau.geojson"
CELL_M = 1.0
PATH_MAX_WIDTH_M = 6  # wider paved areas (streets, squares) stay Town & stone
RIVER_BANK_M = 10
MIN_PATCH_M2 = 50  # smaller specks merge into neighbours in the vector output
SIMPLIFY_M = 2.0
NEIGHBOURHOOD_M = 100
PAVED = 20
WATER = 60


class Biome(Enum):
    RIVER = 1
    WOODS = 2
    MEADOWS = 3
    FIELDS = 4
    TOWN = 5

    @property
    def label(self) -> str:
        return {Biome.RIVER: "River & banks", Biome.WOODS: "Woods & bushes", Biome.MEADOWS: "Meadows & parks",
                Biome.FIELDS: "Fields & vineyards", Biome.TOWN: "Town & stone"}[self]


BIOME_BY_CLASS: dict[int, Biome] = {60: Biome.RIVER, 70: Biome.WOODS, 80: Biome.WOODS, 91: Biome.MEADOWS,
                                    92: Biome.FIELDS, 93: Biome.FIELDS, 10: Biome.TOWN, 20: Biome.TOWN, 30: Biome.TOWN}


def _disk(radius_cells: int) -> np.ndarray:
    y, x = np.ogrid[-radius_cells:radius_cells + 1, -radius_cells:radius_cells + 1]
    return x * x + y * y <= radius_cells * radius_cells


def _rasterize_classes(bounds: tuple[float, float, float, float]) -> tuple[np.ndarray, Affine]:
    minx, miny, maxx, maxy = bounds
    width, height = int(np.ceil((maxx - minx) / CELL_M)), int(np.ceil((maxy - miny) / CELL_M))
    transform = from_origin(minx, maxy, CELL_M, CELL_M)
    land_cover = gpd.read_file(LAND_COVER)
    log.info("rasterizing %d land-cover polygons to %dx%d", len(land_cover), width, height)
    codes = rasterio.features.rasterize(zip(land_cover.geometry, land_cover["code"]), out_shape=(height, width),
                                        transform=transform, fill=0, dtype="uint8")
    return codes, transform


def _biome_raster(codes: np.ndarray, transform: Affine) -> np.ndarray:
    lookup = np.zeros(256, dtype="uint8")
    for code, biome in BIOME_BY_CLASS.items():
        lookup[code] = biome.value
    biomes = lookup[codes]

    paved = codes == PAVED
    wide_paved = ndimage.binary_opening(paved, structure=_disk(int(PATH_MAX_WIDTH_M / 2 / CELL_M)))
    to_fill = (paved & ~wide_paved) | (biomes == 0)
    log.info("paths removed: %.1f ha", to_fill.sum() * CELL_M ** 2 / 10_000)
    nearest = ndimage.distance_transform_edt(to_fill, return_distances=False, return_indices=True)
    biomes = biomes[nearest[0], nearest[1]]

    water = gpd.GeoSeries(gpd.read_file(LAND_COVER, where=f"code = {WATER}").geometry, crs=METRIC_CRS)
    courses = gpd.read_file(WATERCOURSES).to_crs(METRIC_CRS).geometry
    river = gpd.GeoSeries([*water, *courses], crs=METRIC_CRS).buffer(RIVER_BANK_M)
    river_mask = rasterio.features.geometry_mask(river, out_shape=biomes.shape, transform=transform, invert=True)
    biomes[river_mask] = Biome.RIVER.value
    return biomes


def _vectorize(biomes: np.ndarray, transform: Affine) -> gpd.GeoDataFrame:
    sieved = rasterio.features.sieve(biomes, size=int(MIN_PATCH_M2 / CELL_M ** 2))
    shapes = rasterio.features.shapes(sieved, transform=transform)
    frame = gpd.GeoDataFrame([{"biome": Biome(int(v)).label, "geometry": shape(g)} for g, v in shapes],
                             crs=METRIC_CRS)
    frame = frame.dissolve(by="biome", as_index=False)
    frame["geometry"] = frame.geometry.simplify(SIMPLIFY_M).make_valid()
    frame["area_ha"] = (frame.area / 10_000).round(1)
    return frame


def _habitat_report(biomes: np.ndarray, transform: Affine) -> list[dict[str, object]]:
    habitats = gpd.read_file(HABITATS_FILE)
    habitats = habitats[habitats.geom_type == "Point"].to_crs(METRIC_CRS)
    radius_cells = int(NEIGHBOURHOOD_M / CELL_M)
    report = []
    for _, habitat in habitats.iterrows():
        row, col = rasterio.transform.rowcol(transform, habitat.geometry.x, habitat.geometry.y)
        window = biomes[row - radius_cells:row + radius_cells + 1, col - radius_cells:col + radius_cells + 1]
        values, counts = np.unique(window[_disk(radius_cells)], return_counts=True)
        shares = sorted(zip(values, counts / counts.sum()), key=lambda vc: -vc[1])
        report.append({"habitat_id": int(habitat["stop"]), "name": habitat["name"],
                       "biome_at_point": Biome(int(biomes[row, col])).label,
                       f"biome_shares_within_{NEIGHBOURHOOD_M}m": {Biome(int(v)).label: round(float(s), 3) for v, s in shares}})
    return report


def build() -> None:
    city = gpd.GeoSeries([box(CITY_BOX.lon_min, CITY_BOX.lat_min, CITY_BOX.lon_max, CITY_BOX.lat_max)],
                         crs=4326).to_crs(METRIC_CRS)
    codes, transform = _rasterize_classes(tuple(city.total_bounds))
    biomes = _biome_raster(codes, transform)
    del codes
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "habitat_biomes.json").write_text(json.dumps(_habitat_report(biomes, transform), indent=1, ensure_ascii=False))
    polygons = gpd.clip(_vectorize(biomes, transform), city.iloc[0])
    polygons["share"] = (polygons.area / polygons.area.sum()).round(4)
    (OUT_DIR / "biome_areas.json").write_text(polygons.drop(columns="geometry").to_json(orient="records", indent=1))
    polygons.to_crs(4326).to_file(OUT_DIR / "biomes_city.geojson", driver="GeoJSON", COORDINATE_PRECISION=6)
    log.info("biomes -> %s", OUT_DIR)
