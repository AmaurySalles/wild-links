"""data.public.lu helpers shared by the layer sources: resolve resources, download, clip to the city box."""
import logging
import os
import zipfile
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd
from pyogrio.errors import DataSourceError
from shapely.errors import GEOSException
from shapely.geometry import box

from pipeline.config import CITY_BOX, METRIC_CRS, SOURCES_DIR
from pipeline.errors import SnapshotError, SourceFetchError
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot

os.environ.setdefault("OGR_GEOJSON_MAX_OBJ_SIZE", "0")  # some AGE layers have single features > 200 MB
log = logging.getLogger(__name__)

API = "https://data.public.lu/api/1/datasets/{slug}/"
CACHE_DIR = SOURCES_DIR / "_cache"
FORMAT_PREFERENCE: tuple[str, ...] = ("geojson", "gpkg", "shp.zip", "zip", "csv")


@dataclass(frozen=True)
class Resource:
    title: str
    format: str
    url: str
    bytes: int


def dataset_resources(client: HttpClient, slug: str) -> list[Resource]:
    payload = client.get_json(API.format(slug=slug))
    return [Resource(r["title"], (r.get("format") or "").lower(), r["url"], r.get("filesize") or 0)
            for r in payload["resources"]]


def preferred_resource(client: HttpClient, slug: str) -> Resource:
    resources = dataset_resources(client, slug)
    by_format = {r.format: r for r in sorted(resources, key=lambda r: r.bytes)}  # largest wins per format (skips style zips)
    for fmt in FORMAT_PREFERENCE:
        if fmt in by_format:
            return by_format[fmt]
    raise LookupError(f"{slug}: no resource in {FORMAT_PREFERENCE}; formats: {sorted(by_format)}")


def cached_download(client: HttpClient, url: str, name: str) -> Path:
    target = CACHE_DIR / name
    return target if target.exists() else client.download(url, target)


def fetch_clipped_layer(client: HttpClient, snapshot: Snapshot, slug: str) -> None:
    """Download a vector layer (once, cached), clip it to the city box and save it as GeoJSON."""
    resource = preferred_resource(client, slug)
    raw = cached_download(client, resource.url, f"{slug}.{resource.format.replace('shp.zip', 'zip')}")
    layers = _layer_paths(raw)
    for stem, path in layers.items():
        frame = gpd.read_file(path, on_invalid="fix")  # biotope cadastre has 2-point rings
        if frame.crs is None:  # forest biotope zip ships without .prj; its bounds are LUREF
            log.warning("%s/%s: no CRS, assuming EPSG:%s", slug, stem, METRIC_CRS)
            frame = frame.set_crs(METRIC_CRS)
        city = gpd.GeoSeries([box(CITY_BOX.lon_min, CITY_BOX.lat_min, CITY_BOX.lon_max, CITY_BOX.lat_max)], crs=4326).to_crs(frame.crs)
        clipped = gpd.clip(frame, city.iloc[0]).to_crs(4326)
        target = snapshot.directory / (f"{slug}.geojson" if len(layers) == 1 else f"{slug}--{stem}.geojson")
        target.parent.mkdir(parents=True, exist_ok=True)
        clipped.to_file(target, driver="GeoJSON")
        snapshot.add_existing(target, resource.url, rows=len(clipped))


def _layer_paths(raw: Path) -> dict[str, str]:
    """Readable paths per layer: every .shp in a zip (any folder), else the file itself."""
    if raw.suffix != ".zip":
        return {raw.stem: str(raw)}
    with zipfile.ZipFile(raw) as archive:
        members = [name for name in archive.namelist() if name.lower().endswith((".shp", ".geojson", ".gpkg"))]
    if not members:
        return {raw.stem: f"zip://{raw}"}  # let GDAL report what's inside
    return {Path(name).stem: f"zip://{raw}!{name}" for name in members}


def fetch_clipped_layers(client: HttpClient, snapshot: Snapshot, slugs: Iterable[str]) -> None:
    """Fetch every layer; one broken layer doesn't stop the others. Raises at the end if any failed."""
    failed: dict[str, str] = {}
    for slug in slugs:
        try:
            fetch_clipped_layer(client, snapshot, slug)
        except (SourceFetchError, LookupError, DataSourceError, GEOSException) as exc:
            log.warning("%s: %s", slug, exc)
            failed[slug] = str(exc)
    if failed:
        snapshot.finish()  # keep the layers that worked
        raise SnapshotError(snapshot.source, ", ".join(failed), "layers failed")
