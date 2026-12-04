"""Illustrated trail map: land cover and rivers drawn as one ink-on-paper SVG.

SVG units are metres in a local equirectangular frame, x = (lon - lon0) * mx and
y = (lat0 - lat) * my. The four numbers sit on the <svg> root as data-* attributes so
web/js/map.js places stops with the same formula; over ~2 km the error is under 1 m.
"""

import json
import logging
from dataclasses import dataclass

import geopandas as gpd
import numpy as np
import pyogrio
import shapely
from pyproj import Geod
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import substring

from pipeline.biomes import WATERCOURSES
from pipeline.config import METRIC_CRS, ROOT, SOURCES_DIR
from pipeline.sources.land_cover import CLASS_FIELD, GDB, LAYER

log = logging.getLogger(__name__)

WEB_DIR = ROOT / "web"
# Swap for WEB_DIR / "data" / "trail-stops-v2.geojson" once issue #17 lands.
DATA_FILE = WEB_DIR / "fixtures" / "trail-stops-v2.geojson"
OUT_FILE = WEB_DIR / "img" / "trail-map.svg"
CACHE_DIR = SOURCES_DIR / "_cache"

PADDING_M = 350
SEED = 7
BUILDINGS, PAVED, WATER, TREES, BUSHES, GRASS = 10, 20, 60, 70, 80, 91
TREE_SPACING_M = 32
BUSH_SPACING_M = 26
TUFT_SPACING_M = 36
GLYPH_SCALE = 1.7  # pictorial-map exaggeration so trees read at street zoom
LABEL_SIZE_M = 46
MAX_LABEL_TILT_DEG = 30
# Stop names use the French name, the AGE layer the Luxembourgish one.
RIVER_LABELS: dict[str, str] = {"Alzette": "Alzette", "Péitruss": "Pétrusse"}

LEAF_COLOURS: dict[str, str] = {
    "green": "#8aa85a",
    "green-deep": "#5f8a4a",
    "yellow": "#f0cd55",
    "amber": "#e8ac3c",
    "orange": "#e07f2e",
    "rust": "#c65a2a",
    "pine": "#3f6b45",
    "pine-light": "#5a8255",
}
LEAF_MIX: tuple[tuple[str, float], ...] = (
    ("green", 0.27),
    ("green-deep", 0.18),
    ("yellow", 0.17),
    ("amber", 0.14),
    ("orange", 0.15),
    ("rust", 0.09),
)
PINE_MIX: tuple[tuple[str, float], ...] = (("pine", 0.6), ("pine-light", 0.4))

STYLE = """
.trail-map{--ink:var(--map-ink,#22348c);--paper:var(--map-paper,#f4ecdc)}
.tm-paper{fill:var(--paper)}
.tm-fold{fill:url(#fold)}
.tm-street{fill:var(--map-street,#f1e0cb)}
.tm-bldg{fill:var(--map-block,#f4ecdc);stroke:var(--ink);stroke-width:.8;
stroke-opacity:.35;stroke-linejoin:round}
.tm-wood{fill:var(--ink);fill-opacity:.05}
.tm-water{fill:var(--map-water,#cfd9ef);stroke:var(--ink);stroke-width:1.8;
stroke-linejoin:round}
.tm-stream{fill:none;stroke:var(--ink);stroke-width:3;stroke-linecap:round;
stroke-linejoin:round}
.tm-ink{fill:var(--crown,var(--paper));stroke:var(--ink);stroke-width:1.1;
stroke-linejoin:round;stroke-linecap:round}
.tm-line{fill:none;stroke:var(--ink);stroke-width:1.1;stroke-linecap:round}
.tm-solid{fill:var(--crown,var(--ink))}
.tm-tuft{fill:none;stroke:var(--ink);stroke-width:.9;stroke-linecap:round;
opacity:.55}
.tm-label{font-family:var(--f-hand,"Patrick Hand",cursive);fill:var(--ink);
letter-spacing:.14em;text-transform:uppercase}
.tm-bar{fill:none;stroke:var(--ink);stroke-width:3;stroke-linecap:round}
""" + "".join(
    f".tm-{name}{{--crown:{colour}}}\n" for name, colour in LEAF_COLOURS.items()
)

# Drawn at 1 unit = 1 m, anchored at the trunk base, scaled by GLYPH_SCALE.
GLYPHS: dict[str, str] = {
    "tree": '<path class="tm-line" d="M0 0V-8"/>'
    '<path class="tm-ink" d="M-6-10a4 4 0 0 1 1-7a4.5 4.5 0 0 1 8-1a4 4 0 0 1 3 7'
    'a4 4 0 0 1-6 3a4 4 0 0 1-6-2z"/><path class="tm-line" d="M-2-13q2-2 4 0"/>',
    "tree-solid": '<path class="tm-line" d="M0 0V-8"/>'
    '<path class="tm-ink tm-solid" d="M-6-10a4 4 0 0 1 1-7a4.5 4.5 0 0 1 8-1a4 4 0 0 1 3 7'
    'a4 4 0 0 1-6 3a4 4 0 0 1-6-2z"/>',
    "pine": '<path class="tm-line" d="M0 0V-4"/><path class="tm-ink tm-solid" d="M0-22L-4-15'
    'H-2L-6-9H-3L-7-4H7L3-9H6L2-15H4Z"/>',
    "poplar": '<path class="tm-line" d="M0 0V-6"/>'
    '<ellipse class="tm-ink" cx="0" cy="-14" rx="3.6" ry="9"/>'
    '<path class="tm-line" d="M0-20V-9"/>',
    "bush": '<path class="tm-ink" d="M-6 0a3.5 3.5 0 0 1 2-5a3.5 3.5 0 0 1 7-1'
    'a3 3 0 0 1 3 6z"/>',
    "tuft": '<path class="tm-tuft" d="M-3 0l-1-4M0 0V-5M3 0l1-4"/>',
}
TREE_MIX: tuple[tuple[str, float], ...] = (
    ("tree", 0.7),
    ("tree-solid", 0.07),
    ("pine", 0.11),
    ("poplar", 0.12),
)


@dataclass(frozen=True)
class Frame:
    lon0: float
    lat0: float
    mx: float
    my: float
    width: int
    height: int

    def project(self, geom: BaseGeometry) -> BaseGeometry:
        return shapely.transform(
            geom,
            lambda c: np.column_stack(
                ((c[:, 0] - self.lon0) * self.mx, (self.lat0 - c[:, 1]) * self.my)
            ),
        )

    def lonlat_box(self) -> Polygon:
        return box(
            self.lon0,
            self.lat0 - self.height / self.my,
            self.lon0 + self.width / self.mx,
            self.lat0,
        )


def _frame(stops: gpd.GeoDataFrame) -> Frame:
    lon_min, lat_min, lon_max, lat_max = stops.total_bounds
    lon_c, lat_c = (lon_min + lon_max) / 2, (lat_min + lat_max) / 2
    geod = Geod(ellps="WGS84")
    mx = geod.inv(lon_c - 0.005, lat_c, lon_c + 0.005, lat_c)[2] / 0.01
    my = geod.inv(lon_c, lat_c - 0.005, lon_c, lat_c + 0.005)[2] / 0.01
    return Frame(
        lon0=lon_min - PADDING_M / mx,
        lat0=lat_max + PADDING_M / my,
        mx=mx,
        my=my,
        width=int(np.ceil((lon_max - lon_min) * mx + 2 * PADDING_M)),
        height=int(np.ceil((lat_max - lat_min) * my + 2 * PADDING_M)),
    )


def _land_cover(frame: Frame) -> gpd.GeoDataFrame:
    area = gpd.GeoSeries([frame.lonlat_box()], crs=4326)
    bbox = tuple(area.to_crs(METRIC_CRS).total_bounds)
    cache = (
        CACHE_DIR / f"trail_map_land_cover_{'_'.join(f'{v:.0f}' for v in bbox)}.gpkg"
    )
    if cache.exists():
        land_cover = gpd.read_file(cache)
    else:
        log.info("reading land cover from the remote GDB (~1 min)")
        land_cover = pyogrio.read_dataframe(
            GDB, layer=LAYER, bbox=bbox, columns=[CLASS_FIELD]
        )
        land_cover = land_cover.rename(columns={CLASS_FIELD: "code"})
        land_cover["code"] = land_cover["code"].astype(int)
        cache.parent.mkdir(parents=True, exist_ok=True)
        land_cover.to_file(cache, driver="GPKG")
    return gpd.clip(land_cover.to_crs(4326), area.iloc[0])


def _class_geometry(
    land_cover: gpd.GeoDataFrame,
    frame: Frame,
    code: int,
    simplify_m: float,
    close_m: float,
    min_area_m2: float,
) -> BaseGeometry:
    """Generalise one land-cover class; LIS-L maps single tree crowns and kerbs."""
    parts = land_cover[land_cover["code"] == code].geometry
    merged = frame.project(shapely.union_all(parts.make_valid().values))
    if close_m:
        merged = merged.buffer(close_m, quad_segs=2).buffer(-close_m, quad_segs=2)
    polygons = [
        Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area >= min_area_m2])
        for p in shapely.get_parts(merged.simplify(simplify_m))
        if isinstance(p, Polygon) and p.area >= min_area_m2
    ]
    return shapely.MultiPolygon(polygons).buffer(0)


def _rivers(frame: Frame) -> dict[str, BaseGeometry]:
    courses = gpd.clip(gpd.read_file(WATERCOURSES).to_crs(4326), frame.lonlat_box())
    return {
        RIVER_LABELS.get(name, name): shapely.line_merge(
            frame.project(shapely.union_all(lines.values))
        )
        for name, lines in courses.groupby("Name_2021").geometry
    }


def _wobble(coords: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Offset each vertex sideways by a few smooth waves so lines look hand-drawn."""
    if len(coords) < 3:
        return coords
    tangent = np.gradient(coords, axis=0)
    length = np.hypot(tangent[:, 0], tangent[:, 1])
    length[length == 0] = 1
    normal = np.column_stack((-tangent[:, 1], tangent[:, 0])) / length[:, None]
    dist = np.concatenate(([0], np.cumsum(np.hypot(*np.diff(coords, axis=0).T))))
    offset = sum(
        amplitude * np.sin(dist / wavelength + rng.uniform(0, 2 * np.pi))
        for amplitude, wavelength in ((0.7, 6), (0.9, 19), (1.6, 60))
    )
    return coords + normal * offset[:, None]


def _rings(geom: BaseGeometry) -> list[tuple[np.ndarray, bool]]:
    rings: list[tuple[np.ndarray, bool]] = []
    for part in shapely.get_parts(geom):
        if isinstance(part, Polygon):
            for ring in (part.exterior, *part.interiors):
                rings.append((np.asarray(ring.coords), True))
        elif isinstance(part, LineString):
            rings.append((np.asarray(part.coords), False))
        elif hasattr(part, "geoms"):
            rings += _rings(part)
    return rings


def _d(
    geom: BaseGeometry, rng: np.random.Generator | None = None, decimals: int = 0
) -> str:
    out = []
    for coords, closed in _rings(geom):
        if rng is not None:
            densified = shapely.segmentize(LineString(coords), 3)
            coords = _wobble(np.asarray(densified.coords), rng)
        points = "L".join(f"{x:.{decimals}f} {y:.{decimals}f}" for x, y in coords)
        out.append(f"M{points}{'Z' if closed else ''}")
    return "".join(out)


def _scatter(
    area: BaseGeometry, spacing: float, rng: np.random.Generator
) -> np.ndarray:
    if area.is_empty:
        return np.empty((0, 2))
    minx, miny, maxx, maxy = area.bounds
    gx, gy = np.meshgrid(np.arange(minx, maxx, spacing), np.arange(miny, maxy, spacing))
    points = np.column_stack((gx.ravel(), gy.ravel()))
    points += rng.uniform(-0.45, 0.45, points.shape) * spacing
    shapely.prepare(area)
    return points[shapely.contains_xy(area, points[:, 0], points[:, 1])]


def _glyphs(
    woods: BaseGeometry,
    bushes: BaseGeometry,
    grass: BaseGeometry,
    rng: np.random.Generator,
) -> str:
    trees = _scatter(woods.buffer(-4), TREE_SPACING_M, rng)
    names, weights = zip(*TREE_MIX)
    placed = [
        (x, y, str(kind))
        for (x, y), kind in zip(trees, rng.choice(names, size=len(trees), p=weights))
    ]
    placed += [
        (x, y, "bush") for x, y in _scatter(bushes.buffer(-3), BUSH_SPACING_M, rng)
    ]
    placed += [
        (x, y, "tuft") for x, y in _scatter(grass.buffer(-3), TUFT_SPACING_M, rng)
    ]
    placed.sort(key=lambda p: p[1])  # lower glyphs overlap higher ones, as when drawn
    uses = []
    for x, y, kind in placed:
        css_class = ""
        if kind != "tuft":
            shades, odds = zip(*(PINE_MIX if kind == "pine" else LEAF_MIX))
            css_class = f' class="tm-{rng.choice(shades, p=odds)}"'
        uses.append(f'<use href="#{kind}" x="{x:.0f}" y="{y:.0f}"{css_class}/>')
    log.info("%d glyphs", len(uses))
    return "".join(uses)


def _label_path(
    river: BaseGeometry, stops: np.ndarray, inner: Polygon, text: str
) -> LineString | None:
    """Pick the gentlest-sloping stretch inside the map that keeps clear of stops."""
    line = max(shapely.get_parts(river), key=lambda part: part.length)
    span = len(text) * LABEL_SIZE_M * 0.85
    if line.length < span * 1.2:
        return None
    best: LineString | None = None
    best_gap = -1.0
    for start in np.linspace(0, line.length - span, 40):
        candidate = substring(line, start, start + span).simplify(12)
        (x0, y0), (x1, y1) = candidate.coords[0], candidate.coords[-1]
        tilt = abs(np.degrees(np.arctan2(y1 - y0, x1 - x0)))
        if min(tilt, 180 - tilt) > MAX_LABEL_TILT_DEG or not inner.contains(candidate):
            continue
        gap = float(shapely.distance(candidate, shapely.points(stops)).min())
        if gap > best_gap:
            best, best_gap = candidate, gap
    if best is not None and best.coords[-1][0] < best.coords[0][0]:
        best = best.reverse()
    return best


def _labels(
    rivers: dict[str, BaseGeometry], stops: np.ndarray, frame: Frame
) -> tuple[str, str]:
    inner = box(150, 150, frame.width - 150, frame.height - 150)
    paths, texts = [], []
    for i, (name, river) in enumerate(rivers.items()):
        path = _label_path(river, stops, inner, name)
        if path is None:
            continue
        paths.append(f'<path id="river-{i}" d="{_d(path)}"/>')
        texts.append(
            f'<text class="tm-label" font-size="{LABEL_SIZE_M}" dy="-14">'
            f'<textPath href="#river-{i}">{name}</textPath></text>'
        )
    return "".join(paths), "".join(texts)


def _furniture(frame: Frame) -> str:
    x, y = 80, frame.height - 90
    scale = (
        f'<g transform="translate({x} {y})">'
        '<path class="tm-bar" d="M0 0H200M0-12V12M100-8V8M200-12V12"/>'
        '<text class="tm-label" font-size="34" y="-24">200 m</text></g>'
    )
    cx, cy = frame.width - 110, 130
    compass = (
        f'<g transform="translate({cx} {cy})">'
        '<path class="tm-bar" d="M0 40V-50M-14-32L0-52L14-32"/>'
        '<text class="tm-label" font-size="40" x="-11" y="88">N</text></g>'
    )
    return scale + compass


def render(
    frame: Frame,
    land_cover: gpd.GeoDataFrame,
    rivers: dict[str, BaseGeometry],
    stops: np.ndarray,
) -> str:
    rng = np.random.default_rng(SEED)
    streets = _class_geometry(land_cover, frame, PAVED, 2.0, 0, 80)
    buildings = _class_geometry(land_cover, frame, BUILDINGS, 1.2, 1.5, 30)
    water = _class_geometry(land_cover, frame, WATER, 1.0, 0, 50)
    woods = _class_geometry(land_cover, frame, TREES, 3.0, 5, 300)
    bushes = _class_geometry(land_cover, frame, BUSHES, 2.5, 3, 120)
    grass = _class_geometry(land_cover, frame, GRASS, 3.0, 3, 200)
    streams = shapely.union_all(list(rivers.values())).difference(water.buffer(2))
    label_paths, labels = _labels(rivers, stops, frame)
    defs = "".join(
        f'<g id="{name}" transform="scale({GLYPH_SCALE})">{body}</g>'
        for name, body in GLYPHS.items()
    )
    fold = (
        '<linearGradient id="fold">'
        '<stop offset="0" stop-color="#000" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#000" stop-opacity=".05"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
    )
    folds = "".join(
        f'<rect class="tm-fold" x="{frame.width * k / 3 - 60:.0f}" y="0" width="120" '
        f'height="{frame.height}"/>'
        for k in (1, 2)
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" class="trail-map" '
        f'viewBox="0 0 {frame.width} {frame.height}" '
        f'data-lon0="{frame.lon0:.7f}" data-lat0="{frame.lat0:.7f}" '
        f'data-mx="{frame.mx:.3f}" data-my="{frame.my:.3f}" role="img" '
        f'aria-label="Illustrated map of the trail area">'
        f"<style>{STYLE}</style><defs>{defs}{fold}{label_paths}</defs>"
        f'<rect class="tm-paper" width="{frame.width}" height="{frame.height}"/>'
        f'<path class="tm-street" d="{_d(streets)}"/>'
        f'<path class="tm-wood" d="{_d(woods.union(bushes))}"/>'
        f'<path class="tm-water" d="{_d(water, rng, 1)}"/>'
        f'<path class="tm-stream" d="{_d(streams, rng, 1)}"/>'
        f'<path class="tm-bldg" d="{_d(buildings)}"/>'
        f"<g>{_glyphs(woods, bushes, grass, rng)}</g>"
        f"{labels}{folds}{_furniture(frame)}</svg>\n"
    )


def build() -> None:
    features = json.loads(DATA_FILE.read_text())["features"]
    stops = gpd.GeoDataFrame.from_features(
        [f for f in features if f["geometry"]["type"] == "Point"], crs=4326
    )
    frame = _frame(stops)
    log.info("map frame %d x %d m", frame.width, frame.height)
    stop_xy = np.asarray([frame.project(point).coords[0] for point in stops.geometry])
    svg = render(frame, _land_cover(frame), _rivers(frame), stop_xy)
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(svg)
    log.info("trail map -> %s (%d KB)", OUT_FILE, len(svg.encode()) // 1024)
