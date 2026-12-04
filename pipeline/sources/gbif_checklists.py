"""Read name usages (and optionally distributions) of a GBIF checklist dataset."""
from pipeline.http import HttpClient

API = "https://api.gbif.org/v1"
PAGE = 1000


def checklist_usages(client: HttpClient, dataset_key: str, *, with_distributions: bool) -> list[dict]:  # GBIF usage JSON
    usages: list[dict] = []
    offset = 0
    while True:
        page = client.get_json(f"{API}/species/search", {"datasetKey": dataset_key, "limit": PAGE, "offset": offset})
        usages.extend(page["results"])
        if page["endOfRecords"]:
            break
        offset += PAGE
    if with_distributions:
        for usage in usages:
            usage["distributions"] = client.get_json(f"{API}/species/{usage['key']}/distributions", {"limit": 50})["results"]
    return usages
