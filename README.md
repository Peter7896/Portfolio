# Portfolio

This is the source code for the portfolio shown on the fireable.me website. The site is implemented as a small C++ web server with static HTML, CSS, JavaScript, and image assets.

## Build

```sh
cmake -S . -B build
cmake --build build
```

## Run

```sh
./build/fireable_portfolio
```

On Windows with the default generator, the executable may be under a configuration directory:

```powershell
.\build\fireable_portfolio.exe
```

Set `PORT` to choose a different port. The default is `3000`.

## Optional live cards

The server keeps the same public routes used by the previous implementation:

- `/discord`
- `/spotify`
- `/tachi/game/<game>`
- `/scrobbler/connect/tachi`
- `/scrobbler/disconnect`

Without external credentials these endpoints return a clear unavailable response, which keeps the page usable locally. For a deployment, the live cards can be fed through environment variables:

- `DISCORD_GLOBAL_NAME`
- `DISCORD_USERNAME`
- `DISCORD_USER_ID`
- `DISCORD_AVATAR`
- `DISCORD_STATUS`
- `SPOTIFY_TRACK_NAME`
- `SPOTIFY_ARTISTS`
- `SPOTIFY_ALBUM_IMAGE_URL`
- `SPOTIFY_DURATION_MS`
- `SPOTIFY_PROGRESS_MS`
- `SPOTIFY_IS_PLAYING`
- `TACHI_<GAME>_NAME`
- `TACHI_<GAME>_PLAYCOUNT`
- `TACHI_<GAME>_PLAYTIME_MS`
- `TACHI_<GAME>_RATING`
- `TACHI_CONNECT_URL`
- `TACHI_DISCONNECT_URL`
