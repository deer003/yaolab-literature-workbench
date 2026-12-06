"""Local HTTP workbench server for Yao Lab Literature Workbench.

Serves the web UI (`web/`), persists reading state/notes (`data/user_state.json`),
and triggers live literature fetches via `scripts/fetcher.py`.
Uses pure Python stdlib.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import re
import sys
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent
WEB_DIR = REPO_ROOT / "web"
DATA_DIR = REPO_ROOT / "data"
SCRIPTS_DIR = REPO_ROOT / "scripts"
PAPERS_FILE = DATA_DIR / "papers.json"
USER_STATE_FILE = DATA_DIR / "user_state.json"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from fetcher import fetch_all, write_outputs  # noqa: E402
from summarizer import enrich_payload_with_summaries  # noqa: E402


def load_json_file(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_user_state(state_obj: dict[str, Any]) -> dict[str, Any]:
    USER_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    clean_state = {
        "starred": dict(state_obj.get("starred") or {}),
        "read": dict(state_obj.get("read") or {}),
        "notes": dict(state_obj.get("notes") or {}),
        "starred_snapshots": dict(state_obj.get("starred_snapshots") or {}),
    }
    USER_STATE_FILE.write_text(
        json.dumps(clean_state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return clean_state


class WorkbenchHandler(BaseHTTPRequestHandler):
    server_version = "YaolabWorkbench/1.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        # Keep terminal clean while still logging requests
        sys.stdout.write(f"[workbench] {self.address_string()} - {format % args}\n")

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        req_path = parsed.path

        if req_path == "/api/health":
            self._send_json(HTTPStatus.OK, {"mode": "local", "status": "ok"})
            return

        if req_path == "/api/data":
            papers = load_json_file(PAPERS_FILE, None)
            archive_index = load_json_file(DATA_DIR / "archive_index.json", None)
            user_state = load_json_file(
                USER_STATE_FILE,
                {"starred": {}, "read": {}, "notes": {}, "starred_snapshots": {}},
            )
            self._send_json(
                HTTPStatus.OK,
                {
                    "papers": papers,
                    "archive_index": archive_index,
                    "user_state": user_state,
                },
            )
            return

        if req_path == "/data/papers.json":
            target = PAPERS_FILE
            if not target.exists():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "papers.json not found"})
                return
            self._serve_file(target)
            return

        if req_path == "/data/archive_index.json":
            target = DATA_DIR / "archive_index.json"
            if not target.exists():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "archive_index.json not found"})
                return
            self._serve_file(target)
            return

        arch_match = re.match(r"^/data/archive/(\d{4}-\d{2})\.json$", req_path)
        if arch_match:
            target = DATA_DIR / "archive" / f"{arch_match.group(1)}.json"
            if not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "archive month not found"})
                return
            self._serve_file(target)
            return

        if req_path == "/data/papers.js":
            target = REPO_ROOT / "docs" / "data" / "papers.js"
            if not target.exists():
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/javascript; charset=utf-8")
                self.end_headers()
                self.wfile.write(b"window.__YAOLAB_PAPERS__ = window.__YAOLAB_PAPERS__ || null;\n")
                return
            self._serve_file(target)
            return

        # Serve static frontend from web/
        rel = req_path.lstrip("/") or "index.html"
        candidate = (WEB_DIR / rel).resolve()
        if not str(candidate).startswith(str(WEB_DIR.resolve())) or not candidate.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")
            return
        self._serve_file(candidate)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        req_path = parsed.path

        if req_path == "/api/state":
            try:
                body = self._read_json_body()
                saved = save_user_state(body)
                self._send_json(HTTPStatus.OK, {"ok": True, "user_state": saved})
            except Exception as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        if req_path == "/api/fetch":
            try:
                body = self._read_json_body()
                start_date = str(body.get("start_date") or "").strip()
                end_date = str(body.get("end_date") or "").strip()
                max_per_group = int(body.get("max_per_group") or 20)
                if not start_date or not end_date:
                    raise ValueError("start_date and end_date are required")
                payload = fetch_all(
                    start_date=start_date,
                    end_date=end_date,
                    max_per_group=max_per_group,
                )
                enrich_payload_with_summaries(payload, REPO_ROOT)
                write_outputs(payload, REPO_ROOT)
                self._send_json(HTTPStatus.OK, {"ok": True, "papers": payload})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})
            return

        if req_path == "/api/export-markdown":
            try:
                body = self._read_json_body()
                markdown = str(body.get("markdown") or "")
                out_path = DATA_DIR / "last_export.md"
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(markdown, encoding="utf-8")
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": True, "path": str(out_path), "bytes": len(markdown.encode("utf-8"))},
                )
            except Exception as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Unknown API endpoint")

    def _serve_file(self, path: Path) -> None:
        ctype, _ = mimetypes.guess_type(str(path))
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype = f"{ctype}; charset=utf-8"
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Yao Lab Literature Workbench local server.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Port to listen on (default: 8765)")
    args = parser.parse_args()

    httpd = ThreadingHTTPServer((args.host, args.port), WorkbenchHandler)
    print(f"YAO LAB Literature Workbench running at http://{args.host}:{args.port}/")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down local workbench server.")
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
