from __future__ import annotations

import argparse
import json
import mimetypes
import os
import posixpath
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .integrations import IntegrationHub
from .pages import arcade_page, home_page, not_found_page, simple_message_page


ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = ROOT / "public"
STATIC_DIR = ROOT / "portfolio" / "static"


class PortfolioRequestHandler(BaseHTTPRequestHandler):
    server_version = "PortfolioPython/1.0"
    integrations = IntegrationHub()

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        path = parsed.path

        if path == "/":
            self.html(home_page())
        elif path == "/arcade":
            self.html(arcade_page(parsed.query))
        elif path == "/discord":
            self.json(self.integrations.discord.current())
        elif path == "/spotify":
            self.json(self.integrations.spotify.current())
        elif path.startswith("/tachi/game/"):
            self.json(self.integrations.tachi.game(path.rsplit("/", 1)[-1]))
        elif path == "/tachi/games":
            self.json(self.integrations.tachi.games())
        elif path == "/scrobbler/connect/tachi":
            self.scrobbler_connect()
        elif path == "/scrobbler/disconnect":
            self.html(simple_message_page("Disconnected", "The scrobbler disconnect request was received."))
        elif path.startswith("/static/"):
            self.static_file(STATIC_DIR, path.removeprefix("/static/"))
        else:
            self.static_file(PUBLIC_DIR, path.removeprefix("/"), fallback_404=True)

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.cors_headers()
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()

    def scrobbler_connect(self) -> None:
        redirect = self.integrations.scrobbler_connect_url()
        if redirect:
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", redirect)
            self.end_headers()
            return

        self.html(
            simple_message_page(
                "Scrobbler not configured",
                "Kamaitachi OAuth credentials are not configured for this environment.",
            ),
            status=HTTPStatus.SERVICE_UNAVAILABLE,
        )

    def json(self, payload: object, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def html(self, body: str, status: HTTPStatus = HTTPStatus.OK) -> None:
        payload = body.encode("utf-8")
        self.send_response(status)
        self.cors_headers()
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def static_file(self, base: Path, raw_path: str, *, fallback_404: bool = False) -> None:
        clean = self.clean_path(raw_path)
        if clean is None:
            self.html(not_found_page(), status=HTTPStatus.NOT_FOUND)
            return

        target = (base / clean).resolve()
        try:
            target.relative_to(base.resolve())
        except ValueError:
            self.html(not_found_page(), status=HTTPStatus.NOT_FOUND)
            return

        if not target.is_file():
            if fallback_404:
                self.html(not_found_page(), status=HTTPStatus.NOT_FOUND)
            else:
                self.send_error(HTTPStatus.NOT_FOUND)
            return

        content = target.read_bytes()
        content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.cors_headers()
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "public, max-age=3600")
        self.end_headers()
        self.wfile.write(content)

    def cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")

    @staticmethod
    def clean_path(raw_path: str) -> str | None:
        path = posixpath.normpath(unquote(raw_path).lstrip("/"))
        if path == ".":
            return None
        if path.startswith("../") or path == "..":
            return None
        return path

    def log_message(self, fmt: str, *args: object) -> None:
        if os.getenv("PORTFOLIO_QUIET"):
            return
        super().log_message(fmt, *args)


def create_server(host: str, port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), PortfolioRequestHandler)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the Fireable portfolio Python server.")
    parser.add_argument("--host", default=os.getenv("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "3000")))
    args = parser.parse_args(argv)

    httpd = create_server(args.host, args.port)
    host, port = httpd.server_address
    print(f"Portfolio server running on http://{host}:{port}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
