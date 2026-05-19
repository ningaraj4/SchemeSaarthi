from __future__ import annotations

import argparse
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read-only JSON feed server for Watchdog exports")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface to bind.")
    parser.add_argument("--port", type=int, default=8010, help="Port to listen on.")
    parser.add_argument(
        "--open-applications",
        default="data/open_applications.json",
        help="Path to the open applications snapshot.",
    )
    parser.add_argument(
        "--enriched-schemes",
        default="data/enriched_schemes.json",
        help="Path to the enriched schemes snapshot.",
    )
    parser.add_argument(
        "--timeline-events",
        default="data/timeline_events.json",
        help="Path to the timeline events snapshot.",
    )
    parser.add_argument(
        "--platform-export",
        default="data/platform_export.json",
        help="Path to the combined platform export snapshot.",
    )
    return parser


def build_handler(route_map: dict[str, Path]):
    class FeedHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            route = urlparse(self.path).path

            if route == "/health":
                self._send_json(
                    {
                        "ok": True,
                        "available_routes": sorted(route_map),
                    },
                    status=HTTPStatus.OK,
                )
                return

            path = route_map.get(route)
            if path is None:
                self._send_json(
                    {
                        "error": "not_found",
                        "message": f"No feed configured for route '{route}'.",
                    },
                    status=HTTPStatus.NOT_FOUND,
                )
                return

            if not path.exists():
                self._send_json(
                    {
                        "error": "missing_file",
                        "message": f"Feed file is missing for route '{route}'.",
                        "path": str(path),
                    },
                    status=HTTPStatus.NOT_FOUND,
                )
                return

            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                self._send_json(
                    {
                        "error": "invalid_json",
                        "message": str(exc),
                        "path": str(path),
                    },
                    status=HTTPStatus.INTERNAL_SERVER_ERROR,
                )
                return

            self._send_json(payload, status=HTTPStatus.OK)

        def log_message(self, format: str, *args) -> None:  # noqa: A003
            return

        def _send_json(self, payload: dict, *, status: HTTPStatus) -> None:
            encoded = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            self.send_response(status.value)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

    return FeedHandler


def main() -> None:
    args = build_parser().parse_args()
    route_map = {
        "/feeds/open-applications": Path(args.open_applications).resolve(),
        "/feeds/enriched-schemes": Path(args.enriched_schemes).resolve(),
        "/feeds/timeline-events": Path(args.timeline_events).resolve(),
        "/feeds/platform-export": Path(args.platform_export).resolve(),
    }
    handler = build_handler(route_map)
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Serving Watchdog feeds on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
