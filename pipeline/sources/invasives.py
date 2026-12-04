"""Invasive species: GRIIS Luxembourg checklist (GBIF) and the neobiota.lu lists (HTML, no API)."""
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot
from pipeline.sources.gbif_checklists import checklist_usages

GRIIS_LU = "a811c07f-206d-46b8-ad59-93af4e2ce7c0"
NEOBIOTA_PAGES: dict[str, str] = {
    "black-list": "https://neobiota.lu/ias-lists/black-list/",
    "watch-list": "https://neobiota.lu/ias-lists/watch-list/",
    "alert-list": "https://neobiota.lu/ias-lists/alert-list/",
}


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    usages = checklist_usages(client, GRIIS_LU, with_distributions=False)
    snapshot.write_json("griis_lu.json", usages, f"https://www.gbif.org/dataset/{GRIIS_LU}")
    for name, url in NEOBIOTA_PAGES.items():
        snapshot.write_bytes(f"neobiota_{name}.html", client.get(url).content, url)
