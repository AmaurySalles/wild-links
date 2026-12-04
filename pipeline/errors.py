"""Domain errors for the pipeline."""


class SourceFetchError(Exception):
    """A source could not be fetched after retries."""

    def __init__(self, source: str, url: str, status: int | None, reason: str) -> None:
        super().__init__(f"[{source}] {reason} (HTTP {status}) for {url}")
        self.source = source
        self.url = url
        self.status = status
        self.reason = reason


class SnapshotError(Exception):
    """A snapshot could not be written or is inconsistent."""

    def __init__(self, source: str, path: str, reason: str) -> None:
        super().__init__(f"[{source}] {reason}: {path}")
        self.source = source
        self.path = path
        self.reason = reason
