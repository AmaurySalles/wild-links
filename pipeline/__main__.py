"""CLI: python -m pipeline fetch [--source NAME ...] | list | biomes | wallet | map"""
import argparse
import logging
import sys

from pyogrio.errors import DataSourceError

from pipeline import biomes, trail_map, wallet
from pipeline.errors import SnapshotError, SourceFetchError
from pipeline.http import HttpClient
from pipeline.snapshot import Snapshot
from pipeline.sources import REGISTRY, Source

log = logging.getLogger("pipeline")


def fetch(sources: list[Source]) -> int:
    failed: list[Source] = []
    for source in sources:
        spec = REGISTRY[source]
        snapshot = Snapshot(source.value, spec.licence)
        log.info("fetching %s", source.value)
        try:
            spec.fetch(HttpClient(source.value), snapshot)
        except (SourceFetchError, SnapshotError, LookupError, OSError, ValueError, DataSourceError) as exc:
            log.error("%s failed: %s", source.value, exc)  # keep going; the summary and exit code report it
            failed.append(source)
            continue
        log.info("%s: %d files -> %s", source.value, len(snapshot.files), snapshot.finish())
    if failed:
        log.error("failed sources: %s", ", ".join(s.value for s in failed))
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline")
    commands = parser.add_subparsers(dest="command", required=True)
    fetch_cmd = commands.add_parser("fetch", help="fetch snapshots into data/sources/")
    fetch_cmd.add_argument("--source", action="append", choices=[s.value for s in Source], help="repeatable; default: all")
    commands.add_parser("list", help="list sources")
    commands.add_parser("biomes", help="derive Biomes into data/biomes/ from the snapshots")
    commands.add_parser("wallet", help="build Collectible card wallet passes into web/wallet/")
    commands.add_parser("map", help="draw the illustrated trail map into web/img/")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if args.command == "list":
        print("\n".join(s.value for s in Source))
        return 0
    if args.command == "biomes":
        biomes.build()
        return 0
    if args.command == "map":
        trail_map.build()
        return 0
    if args.command == "wallet":
        wallet.build()
        return 0
    return fetch([Source(name) for name in args.source] if args.source else list(Source))


if __name__ == "__main__":
    sys.exit(main())
