import http.client
import os
import pathlib
import subprocess
import sys
import time


ROOT = pathlib.Path(__file__).resolve().parents[1]


def find_executable():
    names = ["fireable_portfolio.exe", "fireable_portfolio"]
    roots = [ROOT / "build", ROOT / "build" / "Release", ROOT / "build" / "Debug"]
    for root in roots:
        for name in names:
            candidate = root / name
            if candidate.exists():
                return candidate
    for candidate in (ROOT / "build").rglob("fireable_portfolio*"):
        if candidate.is_file() and candidate.suffix in ("", ".exe"):
            return candidate
    raise RuntimeError("Could not find built fireable_portfolio executable")


def request(port, path):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    connection.request("GET", path)
    response = connection.getresponse()
    body = response.read().decode("utf-8", errors="replace")
    headers = {key.lower(): value for key, value in response.getheaders()}
    connection.close()
    return response.status, headers, body


def assert_true(name, condition, details):
    if not condition:
        raise AssertionError(f"{name}: {details}")
    print(f"PASS {name}: {details}")


def run_server(port, extra_env=None):
    env = os.environ.copy()
    env["PORT"] = str(port)
    for key in [
        "SPOTIFY_TRACK_NAME",
        "DISCORD_GLOBAL_NAME",
        "DISCORD_USERNAME",
        "TACHI_CHUNITHM_NAME",
        "TACHI_CONNECT_URL",
    ]:
        env.pop(key, None)
    if extra_env:
        env.update(extra_env)

    process = subprocess.Popen(
        [str(find_executable())],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    deadline = time.time() + 10
    last_error = None
    while time.time() < deadline:
        if process.poll() is not None:
            output = process.stdout.read() if process.stdout else ""
            raise RuntimeError(f"server exited early with {process.returncode}: {output}")
        try:
            status, _, _ = request(port, "/")
            if status == 200:
                return process
        except OSError as exc:
            last_error = exc
            time.sleep(0.2)
    process.terminate()
    raise RuntimeError(f"server did not become ready: {last_error}")


def stop_server(process):
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def test_unconfigured_routes():
    port = 43117
    process = run_server(port)
    try:
        status, _, body = request(port, "/")
        assert_true("home page", status == 200 and "Hello!" in body, f"status={status}")

        status, _, body = request(port, "/arcade")
        assert_true("arcade page", status == 200 and "Kamaitachi Last.fm Sync" in body, f"status={status}")

        status, headers, body = request(port, "/logo.png")
        assert_true("static asset", status == 200 and headers.get("content-type") == "image/png" and len(body) > 100, f"status={status}")

        status, _, body = request(port, "/nope")
        assert_true("404 page", status == 404 and "404 - Not Found" in body, f"status={status}")

        status, _, body = request(port, "/spotify")
        assert_true("spotify unavailable", status == 503 and "Spotify currently playing data is not available" in body, f"status={status}")

        status, _, body = request(port, "/discord")
        assert_true("discord unavailable", status == 503 and "Discord user data is not available" in body, f"status={status}")

        status, _, body = request(port, "/tachi/game/chunithm")
        assert_true("tachi unavailable", status == 503 and "Game data is not available" in body, f"status={status}")
    finally:
        stop_server(process)


def test_configured_routes():
    port = 43118
    env = {
        "SPOTIFY_TRACK_NAME": "Fixture Song",
        "SPOTIFY_ARTISTS": "One Artist, Two Artist",
        "SPOTIFY_ALBUM_IMAGE_URL": "/bear.png",
        "SPOTIFY_DURATION_MS": "200000",
        "SPOTIFY_PROGRESS_MS": "12345",
        "SPOTIFY_IS_PLAYING": "true",
        "DISCORD_GLOBAL_NAME": "Kimi",
        "DISCORD_USERNAME": "fireable",
        "DISCORD_USER_ID": "329152844261490689",
        "DISCORD_AVATAR": "avatarhash",
        "DISCORD_STATUS": "online",
        "TACHI_CHUNITHM_NAME": "CHUNITHM",
        "TACHI_CHUNITHM_PLAYCOUNT": "42",
        "TACHI_CHUNITHM_PLAYTIME_MS": "3600000",
        "TACHI_CHUNITHM_RATING": "15.1234",
        "TACHI_CONNECT_URL": "https://example.com/connect",
    }
    process = run_server(port, env)
    try:
        status, _, body = request(port, "/spotify")
        assert_true("spotify fixture", status == 200 and "Fixture Song" in body and "One Artist" in body, f"status={status}")

        status, _, body = request(port, "/discord")
        assert_true("discord fixture", status == 200 and "Kimi" in body and "online" in body, f"status={status}")

        status, _, body = request(port, "/tachi/game/chunithm")
        assert_true("tachi fixture", status == 200 and "CHUNITHM" in body and "15.1234" in body, f"status={status}")

        status, headers, _ = request(port, "/scrobbler/connect/tachi")
        assert_true("scrobbler redirect", status == 302 and headers.get("location") == "https://example.com/connect", f"status={status}")
    finally:
        stop_server(process)


if __name__ == "__main__":
    try:
        test_unconfigured_routes()
        test_configured_routes()
    except Exception as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        raise
