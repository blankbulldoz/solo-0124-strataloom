import hashlib
import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class Refused(Exception):
    status: int
    message: str


class Client:
    def __init__(self, url):
        self.root = url.rstrip("/") + "/loom/"

    def post(self, action, **params):
        req = urllib.request.Request(
            self.root + action,
            data=json.dumps(params).encode(),
            headers={"Content-Type": "application/json"},
        )
        start = time.monotonic_ns()
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                raw = response.read()
                headers = response.headers
        except urllib.error.HTTPError as exc:
            with exc:
                raise Refused(exc.code, json.load(exc)["error"]) from None
        stop = time.monotonic_ns()
        if action != "raw":
            return json.loads(raw)
        fields = {
            k[7:].lower(): v
            for k, v in headers.items()
            if k.lower().startswith("x-loom-")
        }
        for field in ("bytes", "seq", "epoch", "calls", "fetched"):
            fields[field] = int(fields[field])
        fields.update(
            start=start,
            stop=stop,
            roundtrip_ms=round((stop - start) / 1e6, 3),
            received=len(raw),
            digest=hashlib.sha256(raw).hexdigest(),
        )
        return fields

    def identity(self):
        snapshot = self.post("state")
        return dict(instance=snapshot["instance"], epoch=snapshot["current"]["epoch"])

    def pick(self, name, **overrides):
        windows = self.post("catalog")["presets"]
        return {**windows[name], **overrides}
