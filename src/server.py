#!/usr/bin/env python3
"""Local settings server for the Spatha X 65K Firefox app."""

from __future__ import annotations

import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paths  # noqa: E402

ROOT = paths.share_dir()
WEB = ROOT / "web"
if not WEB.is_dir():
    WEB = HERE.parent / "web"
sys.path.insert(0, str(ROOT))
import backend  # noqa: E402
import i18n  # noqa: E402

HOST = "127.0.0.1"
PORT = 8765


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB), **kwargs)

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("spatha-app: " + (fmt % args) + "\n")

    def _json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/macros":
            self._json(200, {"macros": backend.load_macros()})
            return
        if path == "/api/language":
            self._json(200, i18n.status_payload())
            return
        if path == "/api/status":
            light = "light=1" in (urlparse(self.path).query or "")
            try:
                data = backend.light_status() if light else backend.full_status()
            except Exception as exc:  # noqa: BLE001
                self._json(500, {"connected": False, "error": str(exc)})
                return
            self._json(200, data)
            return
        if path == "/manifest.json":
            self.path = "/manifest.json"
        super().do_GET()

    def end_headers(self) -> None:  # noqa: N802
        if not urlparse(self.path).path.startswith("/api/"):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path not in ("/api/apply", "/api/macros", "/api/language"):
            self._json(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
            if path == "/api/macros":
                data = {"macros": backend.save_macros(payload)}
            elif path == "/api/language":
                i18n.write_choice(str(payload.get("choice") or "system"))
                data = i18n.status_payload()
            else:
                data = backend.apply_settings(payload)
        except Exception as exc:  # noqa: BLE001
            self._json(400, {"error": str(exc)})
            return
        self._json(200, data)


def main() -> int:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"spatha-app listening on http://{HOST}:{PORT}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
