"""ANF / environment layers: biotope cadastres, public forests, remarkable trees, quiet areas (clipped)."""
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot
from pipeline.sources.public_lu import fetch_clipped_layers

SLUGS: tuple[str, ...] = (
    "cadastre-des-biotopes-du-milieu-ouvert",
    "cadastre-des-biotopes-du-milieu-forestier",
    "forets-publiques",
    "arbres-remarquables",
    "environmental-noise-potential-quiet-areas",
)


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    fetch_clipped_layers(client, snapshot, SLUGS)
