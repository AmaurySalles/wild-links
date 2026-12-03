"""GBIF animal occurrences in the Luxembourg City box (public search API, no account)."""
from pipeline.config import CITY_BOX, YEAR_FROM, YEAR_TO
from pipeline.errors import SnapshotError
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot

URL = "https://api.gbif.org/v1/occurrence/search"
PAGE = 300
SEARCH_OFFSET_LIMIT = 100_000  # GBIF search cannot page beyond this
FIELDS: tuple[str, ...] = ("key", "datasetKey", "speciesKey", "species", "scientificName", "class", "order", "family",
                           "decimalLatitude", "decimalLongitude", "coordinateUncertaintyInMeters", "eventDate", "year",
                           "month", "basisOfRecord", "individualCount", "license")  # no observer names


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    params: dict[str, str | int] = {"geometry": CITY_BOX.as_wkt(), "kingdomKey": 1, "year": f"{YEAR_FROM},{YEAR_TO}",
                                    "hasCoordinate": "true", "hasGeospatialIssue": "false", "limit": PAGE}
    total = client.get_json(URL, {**params, "limit": 0})["count"]
    if total > SEARCH_OFFSET_LIMIT:
        raise SnapshotError(snapshot.source, URL, f"{total} records exceed the search API limit; use the download API")
    rows: list[dict[str, object]] = []
    for offset in range(0, total, PAGE):
        page = client.get_json(URL, {**params, "offset": offset})
        rows.extend({field: record.get(field) for field in FIELDS} for record in page["results"])
    snapshot.write_csv_gz("occurrences.csv.gz", rows, f"{URL}?geometry={CITY_BOX.as_wkt()}&kingdomKey=1&year={YEAR_FROM},{YEAR_TO}")
