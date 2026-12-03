"""AGE LU-SW-BIO raw monitoring data: fish, macroinvertebrates, macrophytes, phytobenthos."""
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot
from pipeline.sources.public_lu import dataset_resources

SLUG = "raw-monitoring-data-for-biological-quality-elements-in-luxembourg-rivers-and-streams"


def fetch(client: HttpClient, snapshot: Snapshot) -> None:
    for resource in dataset_resources(client, SLUG):
        if resource.format == "csv":
            name = resource.url.rsplit("/", 1)[1]
            content = client.get(resource.url).content
            snapshot.write_bytes(name, content, resource.url, rows=content.count(b"\n") - 1)
