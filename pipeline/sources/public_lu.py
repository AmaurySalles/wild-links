"""data.public.lu helpers shared by the layer sources: resolve resources, download, clip to the city box."""
import logging
import os
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd
from pyogrio.errors import DataSourceError
from shapely.geometry import box

from pipeline.config import CITY_BOX, SOURCES_DIR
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


def dataset_resources(client: HttpClient, slug: str) -> list[Resource]:
    payload = client.get_json(API.format(slug=slug))
    return [Resource(r["title"], (r.get("format") or "").lower(), r["url"]) for r in payload["resources"]]


def preferred_resource(client: HttpClient, slug: str) -> Resource:
    resources = dataset_resources(client, slug)
    by_format = {r.format: r for r in reversed(resources)}  # first listed wins per format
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
    frame = gpd.read_file(f"zip://{raw}" if raw.suffix == ".zip" else raw)
    city = gpd.GeoSeries([box(CITY_BOX.lon_min, CITY_BOX.lat_min, CITY_BOX.lon_max, CITY_BOX.lat_max)], crs=4326).to_crs(frame.crs)
    clipped = gpd.clip(frame, city.iloc[0]).to_crs(4326)
    target = snapshot.directory / f"{slug}.geojson"
    target.parent.mkdir(parents=True, exist_ok=True)
    clipped.to_file(target, driver="GeoJSON")
    snapshot.add_existing(target, resource.url, rows=len(clipped))


def fetch_clipped_layers(client: HttpClient, snapshot: Snapshot, slugs: Iterable[str]) -> None:
    """Fetch every layer; one broken layer doesn't stop the others. Raises at the end if any failed."""
    failed: dict[str, str] = {}
    for slug in slugs:
        try:
            fetch_clipped_layer(client, snapshot, slug)
        except (SourceFetchError, LookupError, DataSourceError) as exc:
            log.warning("%s: %s", slug, exc)
            failed[slug] = str(exc)
    if failed:
        snapshot.finish()  # keep the layers that worked
        raise SnapshotError(snapshot.source, ", ".join(failed), "layers failed")
