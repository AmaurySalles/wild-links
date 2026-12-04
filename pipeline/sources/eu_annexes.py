"""EU Habitats Directive Annex II/IV and Birds Directive Annex I (EEA lists on ChecklistBank)."""
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot

API = "https://api.checklistbank.org/dataset/{key}/nameusage/search"
PAGE = 1000
ANNEXES: dict[str, int] = {"habitats_directive_annex_ii": 314298, "habitats_directive_annex_iv": 314304,
                           "birds_directive_annex_i": 314945}


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    for name, key in ANNEXES.items():
        url = API.format(key=key)
        usages: list[dict] = []  # ChecklistBank usage JSON
        offset = 0
        while True:
            page = client.get_json(url, {"limit": PAGE, "offset": offset})
            usages.extend(page.get("result", []))
            offset += PAGE
            if offset >= page["total"]:
                break
        snapshot.write_json(f"{name}.json", usages, f"https://www.checklistbank.org/dataset/{key}")
