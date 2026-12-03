"""Shared configuration: paths, the Luxembourg City box, years, request settings."""
import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "data" / "sources"
HABITATS_FILE = ROOT / "data" / "trail" / "trail-stops-v1.geojson"

USER_AGENT = "wild-links hackathon pipeline (https://github.com/AmaurySalles/wild-links)"
MAX_COMMITTED_BYTES = 5 * 1024 * 1024  # larger snapshot files are git-ignored
METRIC_CRS = 2169  # LUREF / Luxembourg TM


@dataclass(frozen=True)
class BoundingBox:
    lon_min: float
    lat_min: float
    lon_max: float
    lat_max: float

    def as_wkt(self) -> str:
        return (f"POLYGON(({self.lon_min} {self.lat_min},{self.lon_max} {self.lat_min},"
                f"{self.lon_max} {self.lat_max},{self.lon_min} {self.lat_max},{self.lon_min} {self.lat_min}))")


CITY_BOX = BoundingBox(lon_min=6.07, lat_min=49.57, lon_max=6.19, lat_max=49.65)  # as docs/trail/trail-plan.md
YEAR_FROM, YEAR_TO = 2015, 2026


@dataclass(frozen=True)
class HabitatSpecies:
    habitat_id: int
    scientific_name: str
    gbif_key: int


def habitat_species() -> list[HabitatSpecies]:
    """Species attached to Habitats in the hand-edited input file (until ~5 per Habitat are chosen)."""
    features = json.loads(HABITATS_FILE.read_text())["features"]
    return [HabitatSpecies(f["properties"]["stop"], f["properties"]["scientific_name"], f["properties"]["gbif_species_key"])
            for f in features if "gbif_species_key" in f["properties"]]
