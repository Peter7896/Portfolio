from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any


DISCORD_USER_ID = "329152844261490689"


def _json_request(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    timeout: float = 8.0,
) -> Any:
    request = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = response.read().decode("utf-8")
    return json.loads(payload) if payload else None


def _error(message: str) -> dict[str, str]:
    return {"error": message}


@dataclass
class DiscordClient:
    token: str | None = field(default_factory=lambda: os.getenv("DISCORD_TOKEN"))
    status: str = field(default_factory=lambda: os.getenv("DISCORD_STATUS", "offline"))
    _user_cache: dict[str, Any] | None = None
    _last_user_fetch: float = 0.0

    def current(self) -> dict[str, Any]:
        if not self.token:
            return _error("Discord user data is not available.")

        now = time.time()
        if self._user_cache is None or now - self._last_user_fetch > 30:
            try:
                self._user_cache = _json_request(
                    f"https://discord.com/api/v10/users/{DISCORD_USER_ID}",
                    headers={"Authorization": f"Bot {self.token}"},
                )
                self._last_user_fetch = now
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
                return _error(f"Discord user data is not available: {exc}")

        return {
            "status": self.status,
            "user": self._user_cache,
        }


@dataclass
class SpotifyClient:
    client_id: str | None = field(default_factory=lambda: os.getenv("SPOTIFY_CLIENT_ID"))
    client_secret: str | None = field(default_factory=lambda: os.getenv("SPOTIFY_CLIENT_SECRET"))
    refresh_token: str | None = field(default_factory=lambda: os.getenv("SPOTIFY_REFRESH_TOKEN"))
    _access_token: str | None = None
    _last_token_fetch: float = 0.0
    _last_track_fetch: float = 0.0
    _track_cache: dict[str, Any] | None = None

    def _configured(self) -> bool:
        return bool(self.client_id and self.client_secret and self.refresh_token)

    def _access(self) -> str | None:
        if not self._configured():
            return None

        now = time.time()
        if self._access_token and now - self._last_token_fetch < 900:
            return self._access_token

        credentials = f"{self.client_id}:{self.client_secret}".encode("utf-8")
        token = base64.b64encode(credentials).decode("ascii")
        body = urllib.parse.urlencode(
            {
                "grant_type": "refresh_token",
                "refresh_token": self.refresh_token,
            }
        ).encode("ascii")
        try:
            data = _json_request(
                "https://accounts.spotify.com/api/token",
                method="POST",
                headers={
                    "Authorization": f"Basic {token}",
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                body=body,
            )
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError):
            return None

        access_token = data.get("access_token") if isinstance(data, dict) else None
        if access_token:
            self._access_token = access_token
            self._last_token_fetch = now
        return self._access_token

    def current(self) -> dict[str, Any]:
        if not self._configured():
            return _error("Spotify currently playing data is not available.")

        now = time.time()
        if self._track_cache is not None and now - self._last_track_fetch < 1:
            return self._track_cache

        token = self._access()
        if not token:
            return _error("Spotify currently playing data is not available.")

        try:
            data = _json_request(
                "https://api.spotify.com/v1/me/player/currently-playing",
                headers={"Authorization": f"Bearer {token}"},
            )
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
            return _error(f"Spotify currently playing data is not available: {exc}")

        if not data:
            return _error("Spotify currently playing data is not available.")

        self._track_cache = data
        self._last_track_fetch = now
        return data


@dataclass
class TachiClient:
    token: str | None = field(default_factory=lambda: os.getenv("TACHI_CLIENT_KEY"))
    api_base: str = field(default_factory=lambda: os.getenv("TACHI_API_BASE_URL", "https://kamai.tachi.ac/api/v1"))

    def _configured(self) -> bool:
        return bool(self.token)

    def _get(self, path: str) -> Any:
        if not self._configured():
            raise RuntimeError("Tachi data is not available.")
        url = f"{self.api_base.rstrip('/')}/{path.lstrip('/')}"
        data = _json_request(url, headers={"Authorization": f"Bearer {self.token}"})
        if not isinstance(data, dict) or not data.get("success"):
            description = data.get("description", "Unknown Tachi error") if isinstance(data, dict) else "Invalid Tachi response"
            raise RuntimeError(description)
        return data.get("body")

    def game(self, game_id: str) -> dict[str, Any]:
        if not game_id:
            return _error("Invalid game format.")

        try:
            stats = self._get(f"/users/me/games/{game_id}")
            games = self._get("/games")
        except Exception as exc:
            return _error(str(exc))

        game_stats = stats.get("gameStats", {}) if isinstance(stats, dict) else {}
        ranking_data = stats.get("rankingData", {}) if isinstance(stats, dict) else {}
        ratings = game_stats.get("ratings", {}) if isinstance(game_stats, dict) else {}
        default_algorithm = next(iter(ranking_data), None) or next(iter(ratings), None)
        game_config = games.get("configs", {}).get(game_id, {}) if isinstance(games, dict) else {}

        return {
            "game": game_id,
            "gameName": game_config.get("name", game_id),
            "playCount": stats.get("totalScores", 0),
            "playtime": stats.get("playtime", 0),
            "rating": ratings.get(default_algorithm) if default_algorithm else None,
            "colour": "#888888",
        }

    def games(self) -> list[dict[str, Any]] | dict[str, str]:
        try:
            my_games = self._get("/users/me/games")
            all_games = self._get("/games")
        except Exception as exc:
            return _error(str(exc))

        configs = all_games.get("configs", {}) if isinstance(all_games, dict) else {}
        result = []
        for stats in my_games if isinstance(my_games, list) else []:
            game_id = str(stats.get("game", ""))
            ratings = stats.get("ratings", {}) if isinstance(stats, dict) else {}
            result.append(
                {
                    "game": game_id,
                    "gameName": configs.get(game_id, {}).get("name", game_id),
                    "playCount": 0,
                    "playtime": 0,
                    "rating": next(iter(ratings.values()), None),
                    "colour": "#888888",
                }
            )
        return result


@dataclass
class IntegrationHub:
    discord: DiscordClient = field(default_factory=DiscordClient)
    spotify: SpotifyClient = field(default_factory=SpotifyClient)
    tachi: TachiClient = field(default_factory=TachiClient)

    def scrobbler_connect_url(self) -> str | None:
        client_id = os.getenv("TACHI_CLIENT_ID")
        redirect_uri = os.getenv("TACHI_REDIRECT_URI")
        web_base = os.getenv("TACHI_WEB_BASE_URL", "https://kamai.tachi.ac")
        if not client_id or not redirect_uri:
            return None
        query = urllib.parse.urlencode(
            {
                "client_id": client_id,
                "redirect_uri": redirect_uri,
                "response_type": "code",
            }
        )
        return f"{web_base.rstrip('/')}/oauth/authorize?{query}"
