"""MNHNL Luxembourg red lists and the Luxembourgish bird-name checklist (GBIF checklists)."""
from dataclasses import dataclass

from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot
from pipeline.sources.gbif_checklists import checklist_usages


@dataclass(frozen=True)
class Checklist:
    name: str
    dataset_key: str
    has_threat_status: bool  # only some lists carry threatStatus (docs/research/sensitive-species.md)


CHECKLISTS: tuple[Checklist, ...] = (
    Checklist("redlist_breeding_birds_2019", "3e1c76e4-34c5-4c63-bb75-0b686ec0de09", True),
    Checklist("redlist_odonata_2006", "3b66b40e-16bc-41e7-a12a-73eeec006720", True),
    Checklist("redlist_orthoptera_2003", "5e59b985-2924-496d-a509-f0e29982dfad", True),
    Checklist("checklist_amphibia_2003", "ee21b5af-548b-4bb3-b715-de602a2f2b8c", True),
    Checklist("checklist_bats_2002", "63b44d28-d6d1-4993-be93-8ba1c98476d1", False),
    Checklist("atlas_reptiles", "c2022eff-bb19-43d2-addd-10658b3d95fd", False),
    Checklist("common_bird_names_lb", "90c3329b-7e4e-4694-bdea-23402de47459", False),
)


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    for checklist in CHECKLISTS:
        usages = checklist_usages(client, checklist.dataset_key, with_distributions=checklist.has_threat_status)
        snapshot.write_json(f"{checklist.name}.json", usages, f"https://www.gbif.org/dataset/{checklist.dataset_key}")
