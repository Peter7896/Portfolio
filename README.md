# Portfolio

This repository contains the Fireable portfolio rewritten as a single Python application.

The Python server renders the public pages, serves the existing image assets, and exposes the same live-card endpoints used by the site:

- `/`
- `/arcade`
- `/discord`
- `/spotify`
- `/tachi/game/<id>`
- `/tachi/games`
- `/scrobbler/connect/tachi`
- `/scrobbler/disconnect?uuid=<uuid>`

When external credentials are not configured, the API routes return JSON errors instead of crashing. The frontend treats those responses as unavailable live data, either hiding optional cards or showing unavailable placeholders for the arcade stats.

## Run locally

```bash
python -m portfolio --host 127.0.0.1 --port 3000
```

Then open:

```text
http://127.0.0.1:3000/
```

## Optional environment

The app can run without these values, but live integrations need them:

```text
DISCORD_TOKEN
DISCORD_STATUS
SPOTIFY_CLIENT_ID
SPOTIFY_CLIENT_SECRET
SPOTIFY_REFRESH_TOKEN
TACHI_CLIENT_KEY
TACHI_API_BASE_URL
TACHI_CLIENT_ID
TACHI_REDIRECT_URI
TACHI_WEB_BASE_URL
```

## Docker

```bash
docker build -t fireable-portfolio .
docker run --rm -p 3000:3000 fireable-portfolio
```

## Validation

```bash
python -m compileall portfolio scripts
python scripts/smoke_test.py
```
