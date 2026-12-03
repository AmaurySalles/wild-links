"""Registry of pipeline sources."""
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot
from pipeline.sources import (age_bio, age_layers, anf_biotopes, eu_annexes, gbif_occurrences, inaturalist, invasives,
                              land_cover, mnhnl_checklists, names)


class Source(Enum):
    GBIF_OCCURRENCES = "gbif_occurrences"
    INATURALIST = "inaturalist"
    AGE_BIO = "age_bio"
    AGE_LAYERS = "age_layers"
    ANF_BIOTOPES = "anf_biotopes"
    LAND_COVER = "land_cover"
    MNHNL_CHECKLISTS = "mnhnl_checklists"
    EU_ANNEXES = "eu_annexes"
    INVASIVES = "invasives"
    NAMES = "names"


@dataclass(frozen=True)
class SourceSpec:
    fetch: Callable[[HttpClient, Snapshot], None]
    licence: str


REGISTRY: dict[Source, SourceSpec] = {
    Source.GBIF_OCCURRENCES: SourceSpec(gbif_occurrences.fetch, "per record: CC0-1.0 / CC-BY-4.0 / CC-BY-NC-4.0 (see license column)"),
    Source.INATURALIST: SourceSpec(inaturalist.fetch, "per photo (see licence field); counts CC0"),
    Source.AGE_BIO: SourceSpec(age_bio.fetch, "CC0-1.0"),
    Source.AGE_LAYERS: SourceSpec(age_layers.fetch, "CC0-1.0"),
    Source.ANF_BIOTOPES: SourceSpec(anf_biotopes.fetch, "CC0-1.0"),
    Source.LAND_COVER: SourceSpec(land_cover.fetch, "CC0-1.0"),
    Source.MNHNL_CHECKLISTS: SourceSpec(mnhnl_checklists.fetch, "CC0-1.0"),
    Source.EU_ANNEXES: SourceSpec(eu_annexes.fetch, "CC0-1.0"),
    Source.INVASIVES: SourceSpec(invasives.fetch, "GRIIS: CC-BY-4.0; neobiota.lu: assumed reusable, credit MNHNL"),
    Source.NAMES: SourceSpec(names.fetch, "CC0-1.0 (Wikidata)"),
}
