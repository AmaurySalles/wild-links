"""AGE water layers (status, corridors, restoration, weirs, floods), clipped to the city box."""
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot
from pipeline.sources.public_lu import fetch_clipped_layers

SLUGS: tuple[str, ...] = (  # from docs/research/stop-card-sources.md
    "masses-deau-de-surface-2021-cours-deau",
    "letat-ecologique-des-masses-deaux-de-surface-2021",
    "potentiel-ecologique-2021",
    "eq-biologiques-bio-appreciation-globale-2021",
    "bio-poissons-2021",
    "concept-of-aquatic-habitat-connectivity",
    "cartographie-des-ouvrages-transversaux-2021",
    "cartographie-du-milieu-physique-2021-evaluation-en-5-classes",
    "remeandrage-et-restauration-du-lit-du-cours-deau",
    "introduction-delements-structurels-dans-le-lit-du-cours-deau",
    "retablissement-et-protection-de-conditions-hydrologiques-proche-de-letat-naturel",
    "flood-hazard-maps-100-year-flood",
    "floodplain-1995-flood-event-alzette",
)


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    fetch_clipped_layers(client, snapshot, SLUGS)
