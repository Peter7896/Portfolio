from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def get(url: str) -> tuple[int, str, bytes]:
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Content-Type", ""), exc.read()


def wait_for_server(base_url: str) -> None:
    deadline = time.time() + 15
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            status, _, _ = get(base_url + "/")
            if status == 200:
                return
        except Exception as exc:  # pragma: no cover - diagnostic path
            last_error = exc
        time.sleep(0.2)
    raise RuntimeError(f"server did not start: {last_error}")


def assert_contains(body: bytes, text: str) -> None:
    decoded = body.decode("utf-8", errors="replace")
    if text not in decoded:
        raise AssertionError(f"missing {text!r} in response")


def main() -> int:
    port = free_port()
    env = os.environ.copy()
    env["PORTFOLIO_QUIET"] = "1"
    command = [sys.executable, "-m", "portfolio", "--host", "127.0.0.1", "--port", str(port)]
    process = subprocess.Popen(command, cwd=ROOT, env=env)
    base_url = f"http://127.0.0.1:{port}"
    try:
        wait_for_server(base_url)

        status, content_type, body = get(base_url + "/")
        assert status == 200
        assert "text/html" in content_type
        assert_contains(body, "Hello!")
        assert_contains(body, "Project: Afternight")

        status, _, body = get(base_url + "/arcade")
        assert status == 200
        assert_contains(body, "Kamaitachi Last.fm Sync")
        assert_contains(body, "data-game=\"chunithm\"")

        status, content_type, body = get(base_url + "/logo.png")
        assert status == 200
        assert content_type.startswith("image/")
        assert len(body) > 100

        for path in ["/discord", "/spotify", "/tachi/game/chunithm"]:
            status, content_type, body = get(base_url + path)
            assert status == 200
            assert "application/json" in content_type
            data = json.loads(body.decode("utf-8"))
            assert "error" in data

        status, _, body = get(base_url + "/not-a-real-route")
        assert status == 404
        assert_contains(body, "404 - Not Found")
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)

    print("smoke test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
