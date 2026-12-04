"""Names and cross-IDs per Habitat species from Wikidata (labels lb/fr/en, Wikipedia titles, iNat/IUCN IDs)."""
from pipeline.config import habitat_species
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot

API = "https://www.wikidata.org/w/api.php"
LANGUAGES = "lb|fr|en|de"
SITES = "lbwiki|frwiki|enwiki|dewiki"
CLAIMS: dict[str, str] = {"P3151": "inaturalist_taxon_id", "P627": "iucn_taxon_id", "P141": "iucn_status_item"}


def claim_value(entity: dict, prop: str) -> str | None:  # Wikidata entity JSON
    for claim in entity.get("claims", {}).get(prop, []):
        value = claim["mainsnak"].get("datavalue", {}).get("value")
        return value["id"] if isinstance(value, dict) else value
    return None


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    for species in habitat_species():
        hits = client.get_json(API, {"action": "query", "list": "search", "format": "json",
                                     "srsearch": f"haswbstatement:P846={species.gbif_key}"})["query"]["search"]
        if not hits:
            continue  # no Wikidata item; the missing file shows the gap
        qid = hits[0]["title"]
        entity = client.get_json(API, {"action": "wbgetentities", "ids": qid, "format": "json", "props": "labels|sitelinks|claims",
                                       "languages": LANGUAGES, "sitefilter": SITES})["entities"][qid]
        record = {"gbif_key": species.gbif_key, "scientific_name": species.scientific_name, "wikidata": qid,
                  "labels": {lang: label["value"] for lang, label in entity.get("labels", {}).items()},
                  "wikipedia": {site: link["title"] for site, link in entity.get("sitelinks", {}).items()},
                  **{field: claim_value(entity, prop) for prop, field in CLAIMS.items()}}
        snapshot.write_json(f"{species.gbif_key}.json", record, f"https://www.wikidata.org/wiki/{qid}")
