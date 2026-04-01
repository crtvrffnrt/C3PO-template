from __future__ import annotations

import argparse
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app.catalog import list_profiles
from app.engine import ROOT, run_engine


class ApiHandler(BaseHTTPRequestHandler):
    server_version = "UnifiedEngineHTTP/0.2"

    def _write_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self._write_json({"ok": True})

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._write_json({"ok": True, "service": "template-unified-engine"})
            return
        if parsed.path == "/api/catalog":
            self._write_json({"profiles": list_profiles()})
            return
        if parsed.path == "/api/example":
            params = parse_qs(parsed.query)
            query = params.get("q", ["Build me a reusable Entra MFA rollout helper"])[0]
            self._write_json({"query": query, "preview_route": run_engine(user_input=query, output_dir=ROOT / "output" / "api-preview")["routing"]})
            return
        self._write_json({"error": "not_found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if self.path != "/api/run":
            self._write_json({"error": "not_found"}, status=HTTPStatus.NOT_FOUND)
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            self._write_json({"error": "invalid_json"}, status=HTTPStatus.BAD_REQUEST)
            return
        result = run_engine(
            mode=payload.get("mode"),
            user_input=payload.get("input", ""),
            config_path=Path(payload["config"]) if payload.get("config") else None,
            debug=bool(payload.get("debug", False)),
            output_dir=ROOT / "output" / "api-runs",
        )
        self._write_json(result)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args(argv)
    server = ThreadingHTTPServer((args.host, args.port), ApiHandler)
    print(f"Serving unified engine API on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main([]))
