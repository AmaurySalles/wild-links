"""iNaturalist: species counts in the city box; month histograms and photos per Habitat species."""
from pipeline.config import CITY_BOX, habitat_species
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot

API = "https://api.inaturalist.org/v1"
LUXEMBOURG_PLACE_ID = 8147
PHOTO_LICENCES = "cc0,cc-by,cc-by-sa,cc-by-nc,cc-by-nc-sa,cc-by-nd,cc-by-nc-nd"  # frontend decides which to show
PHOTOS_PER_SPECIES = 30


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    box_params: dict[str, str | int] = {"swlat": CITY_BOX.lat_min, "swlng": CITY_BOX.lon_min,
                                        "nelat": CITY_BOX.lat_max, "nelng": CITY_BOX.lon_max}
    counts: list[dict] = []  # iNat taxon payloads; schema not typed here
    page = 1
    while True:
        payload = client.get_json(f"{API}/observations/species_counts", {**box_params, "per_page": 500, "page": page})
        counts.extend(payload["results"])
        if page * 500 >= payload["total_results"]:
            break
        page += 1
    snapshot.write_json("species_counts.json", counts, f"{API}/observations/species_counts")

    for species in habitat_species():
        taxon = client.get_json(f"{API}/taxa", {"q": species.scientific_name, "rank": "species", "per_page": 1})["results"]
        if not taxon:
            continue  # not on iNaturalist; reported by the missing histogram file
        taxon_id = taxon[0]["id"]
        histogram = client.get_json(f"{API}/observations/histogram",
                                    {"taxon_id": taxon_id, "place_id": LUXEMBOURG_PLACE_ID, "interval": "month_of_year"})
        snapshot.write_json(f"histograms/{species.gbif_key}.json", histogram["results"]["month_of_year"],
                            f"{API}/observations/histogram?taxon_id={taxon_id}&place_id={LUXEMBOURG_PLACE_ID}")
        observations = client.get_json(f"{API}/observations",
                                       {"taxon_id": taxon_id, "place_id": LUXEMBOURG_PLACE_ID, "quality_grade": "research",
                                        "photo_license": PHOTO_LICENCES, "per_page": PHOTOS_PER_SPECIES, "order_by": "votes"})
        photos = [{"observation_id": obs["id"], "url": photo["url"].replace("square", "medium"),
                   "licence": photo["license_code"], "credit": photo["attribution"]}
                  for obs in observations["results"] for photo in obs["photos"][:1]]
        snapshot.write_json(f"photos/{species.gbif_key}.json", photos, f"{API}/observations?taxon_id={taxon_id}")
