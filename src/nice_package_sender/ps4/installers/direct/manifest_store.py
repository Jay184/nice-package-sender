import time
import uuid
from dataclasses import asdict

from .models import PKGManifest


class ManifestStore:
    def __init__(self, ttl_seconds: int = 300) -> None:
        self._store: dict[str, dict] = {}
        self.ttl = ttl_seconds

    def create(self, manifest: PKGManifest) -> str:
        mid = str(uuid.uuid4())

        self._store[mid] = {
            "data": asdict(manifest),
            "expires": time.time() + self.ttl,
            "used": False,
        }

        return mid

    def get(self, mid: str) -> dict | None:
        entry = self._store.get(mid)
        if not entry:
            return None

        if time.time() > entry["expires"]:
            self._store.pop(mid, None)
            return None

        entry["used"] = True
        return entry["data"]

    def cleanup(self) -> None:
        now = time.time()
        expired = [k for k, v in self._store.items() if v["expires"] < now]
        for k in expired:
            self._store.pop(k, None)
