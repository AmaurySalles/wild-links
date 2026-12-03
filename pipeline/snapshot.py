"""Write snapshot files for one source plus its manifest.json."""
import csv
import gzip
import hashlib
import io
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from pipeline.config import MAX_COMMITTED_BYTES, SOURCES_DIR
from pipeline.errors import SnapshotError


@dataclass(frozen=True)
class SnapshotFile:
    path: str
    url: str
    sha256: str
    bytes: int
    rows: int | None


@dataclass
class Snapshot:
    source: str
    licence: str
    files: list[SnapshotFile] = field(default_factory=list)

    @property
    def directory(self) -> Path:
        return SOURCES_DIR / self.source

    def write_bytes(self, name: str, content: bytes, url: str, rows: int | None = None) -> Path:
        target = self.directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        self.add_existing(target, url, rows)
        return target

    def write_json(self, name: str, payload: object, url: str) -> Path:
        rows = len(payload) if isinstance(payload, list) else None
        return self.write_bytes(name, json.dumps(payload, ensure_ascii=False, indent=1).encode(), url, rows)

    def write_csv_gz(self, name: str, rows: list[dict[str, object]], url: str) -> Path:
        if not rows:
            raise SnapshotError(self.source, name, "no rows to write")
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
        return self.write_bytes(name, gzip.compress(buffer.getvalue().encode()), url, len(rows))

    def add_existing(self, target: Path, url: str, rows: int | None = None) -> None:
        if not target.is_file():
            raise SnapshotError(self.source, str(target), "file missing")
        content = target.read_bytes()
        relative = str(target.relative_to(self.directory))
        self.files = [f for f in self.files if f.path != relative]
        self.files.append(SnapshotFile(relative, url, hashlib.sha256(content).hexdigest(), len(content), rows))

    def finish(self) -> Path:
        """Write manifest.json and a .gitignore listing files too large to commit."""
        self.directory.mkdir(parents=True, exist_ok=True)
        manifest = {"source": self.source, "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "licence": self.licence, "files": [asdict(f) for f in sorted(self.files, key=lambda f: f.path)]}
        (self.directory / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
        large = sorted(f.path for f in self.files if f.bytes > MAX_COMMITTED_BYTES)
        ignore = self.directory / ".gitignore"
        if large:
            ignore.write_text("# > 5 MB, re-fetch with: python -m pipeline fetch --source " + self.source + "\n" + "\n".join(large) + "\n")
        elif ignore.exists():
            ignore.unlink()
        return self.directory / "manifest.json"
