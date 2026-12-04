"""GBIF animal occurrences in the Luxembourg City box (public search API, no account)."""
import logging

from pipeline.config import CITY_BOX, YEAR_FROM, YEAR_TO
from pipeline.errors import SnapshotError
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot

log = logging.getLogger(__name__)

URL = "https://api.gbif.org/v1/occurrence/search"
PAGE = 300
SEARCH_OFFSET_LIMIT = 100_000  # GBIF search cannot page beyond this
FIELDS: tuple[str, ...] = ("key", "datasetKey", "speciesKey", "species", "scientificName", "class", "order", "family",
                           "decimalLatitude", "decimalLongitude", "coordinateUncertaintyInMeters", "eventDate", "year",
                           "month", "basisOfRecord", "individualCount", "license")  # no observer names


def _box_params() -> dict[str, str | int]:
    # lat/lon ranges, not geometry=WKT: polygon search takes minutes per page
    return {"decimalLatitude": f"{CITY_BOX.lat_min},{CITY_BOX.lat_max}",
            "decimalLongitude": f"{CITY_BOX.lon_min},{CITY_BOX.lon_max}",
            "kingdomKey": 1, "hasCoordinate": "true", "hasGeospatialIssue": "false"}


def _count(client: HttpClient, params: dict[str, str | int]) -> int:
    return int(client.get_json(URL, {**params, "limit": 0})["count"])


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    """Page one year at a time: deep offsets are slow (~2 min per page past 30k)."""
    rows: list[dict[str, object]] = []
    for year in range(YEAR_FROM, YEAR_TO + 1):
        params = {**_box_params(), "year": year}
        total = _count(client, params)
        if total > SEARCH_OFFSET_LIMIT:
            raise SnapshotError(snapshot.source, URL, f"{year}: {total} records exceed the search API limit")
        for offset in range(0, total, PAGE):
            page = client.get_json(URL, {**params, "limit": PAGE, "offset": offset})
            rows.extend({field: record.get(field) for field in FIELDS} for record in page["results"])
        log.info("gbif %s: %s records", year, total)
    expected = _count(client, {**_box_params(), "year": f"{YEAR_FROM},{YEAR_TO}"})
    if len(rows) != expected:
        raise SnapshotError(snapshot.source, URL, f"paged {len(rows)} records, expected {expected}")
    query = "&".join(f"{k}={v}" for k, v in _box_params().items())
    snapshot.write_csv_gz("occurrences.csv.gz", rows, f"{URL}?{query}&year={YEAR_FROM},{YEAR_TO}")
