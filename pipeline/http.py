"""HTTP client with retries, backoff and per-host rate limits."""
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

from pipeline.config import USER_AGENT
from pipeline.errors import SourceFetchError

RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
MIN_INTERVAL_S: dict[str, float] = {  # politeness / documented limits
    "api.inaturalist.org": 1.0,   # ≤ 60 requests/min
    "www.wikidata.org": 0.5,
    "api.gbif.org": 0.2,
}


class HttpClient:
    def __init__(self, source: str, *, attempts: int = 6, timeout_s: int = 180) -> None:
        self.source = source
        self.attempts = attempts
        self.timeout_s = timeout_s
        self._session = requests.Session()
        self._session.headers["User-Agent"] = USER_AGENT
        self._last_call: dict[str, float] = {}

    def get(self, url: str, params: dict[str, str | int] | None = None) -> requests.Response:
        host = urlparse(url).netloc
        status: int | None = None
        reason = "no response"
        for attempt in range(self.attempts):
            self._throttle(host)
            try:
                response = self._session.get(url, params=params, timeout=self.timeout_s)
            except requests.RequestException as exc:
                reason = f"network error: {exc.__class__.__name__}"  # retried below
            else:
                if response.ok:
                    return response
                status, reason = response.status_code, response.reason
                if status not in RETRY_STATUSES:
                    break
            time.sleep(min(2 ** attempt, 60))
        raise SourceFetchError(self.source, url, status, reason)

    def get_json(self, url: str, params: dict[str, str | int] | None = None) -> dict:  # JSON payloads differ per API
        return self.get(url, params).json()

    def download(self, url: str, target: Path) -> Path:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(self.get(url).content)
        return target

    def _throttle(self, host: str) -> None:
        wait = MIN_INTERVAL_S.get(host, 0.0) - (time.monotonic() - self._last_call.get(host, 0.0))
        if wait > 0:
            time.sleep(wait)
        self._last_call[host] = time.monotonic()
