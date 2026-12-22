"""Bounded requests to a single public repository. Never follow redirects."""

from http.client import HTTPSConnection
import json
import os
import time

REPO = "0xmatchmaker/enso-action-commons"
URL = f"https://github.com/{REPO}"


class GitHub:
    def __init__(self):
        self.deadline = time.monotonic() + 65
        self.remaining = 32

    def __call__(self, path, limit=5_000_000):
        return self._request("GET", path, limit=limit)

    def _request(self, method, path, payload=None, limit=5_000_000):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0 or not self.remaining:
            raise OSError("scan budget exhausted")
        self.remaining -= 1
        conn = HTTPSConnection("api.github.com", timeout=min(8, remaining))
        try:
            body = json.dumps(payload).encode("utf-8") if payload is not None else None
            conn.request(method, f"/repos/{REPO}/{path}", body=body, headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + os.environ["GH_TOKEN"],
                "User-Agent": "enso-commons-maintainer",
                "Accept": "application/vnd.github+json",
            })
            response = conn.getresponse()
            if response.status == 404 and method == "GET":
                raise FileNotFoundError("GitHub HTTP 404")
            if response.status not in (200, 201):
                raise OSError(f"GitHub HTTP {response.status}")
            raw = response.read(limit + 1)
            if len(raw) > limit:
                raise OSError("response too large")
            return json.loads(raw)
        finally:
            conn.close()
