function text(value, fallback = "") {
  return value === undefined || value === null ? fallback : String(value);
}

function setCardEmpty(card) {
  if (card) card.remove();
}

async function getJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${response.status} ${response.statusText}`);
  return response.json();
}

function renderSpotify(card, data) {
  if (!card || data.error || !data.is_playing || !data.item) {
    setCardEmpty(card);
    return;
  }

  const image = data.item.album?.images?.[0]?.url || "/bear.png";
  const artists = (data.item.artists || []).map((artist) => artist.name).join(", ");
  const duration = data.item.duration_ms || 1;
  const progress = Math.max(0, Math.min(100, ((data.progress_ms || 0) / duration) * 100));
  card.classList.remove("loading");
  card.innerHTML = `
    <img src="${image}" class="card-icon" alt="">
    <div class="card-copy">
      <p class="name">${text(data.item.name)}</p>
      <p class="small-title">${text(artists)}</p>
      <div class="timebar"><div class="progress" style="width: ${progress}%"></div></div>
    </div>`;
}

function renderDiscord(card, data) {
  if (!card || data.error || !data.user) {
    setCardEmpty(card);
    return;
  }

  const statusLabels = {
    dnd: "Do not disturb",
    offline: "Offline",
    online: "Online",
    idle: "Idle",
  };
  const user = data.user;
  const status = data.status || "offline";
  const avatar = user.avatar
    ? `https://cdn.discordapp.com/avatars/${user.id}/${user.avatar}.png?size=512`
    : "/bear.png";
  card.classList.remove("loading");
  card.innerHTML = `
    <img src="${avatar}" class="card-icon" alt="">
    <div class="card-copy">
      <p class="small-title">Discord status</p>
      <p class="name">${text(user.global_name || user.username)} (@${text(user.username)})</p>
      <p class="online-status">${statusLabels[status] || "Offline"}</p>
    </div>`;
}

function secondsToHms(milliseconds) {
  const total = Math.floor((milliseconds || 0) / 1000);
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const h = hours > 0 ? `${hours} ${hours === 1 ? "hour" : "hours"}, ` : "";
  const m = minutes > 0 ? `${minutes} ${minutes === 1 ? "minute" : "minutes"}` : "";
  return h + m;
}

const gameNames = {
  chunithm: "CHUNITHM",
  maimai: "maimai",
  wacca: "WACCA",
  ongeki: "ONGEKI",
  jubeat: "jubeat",
  sdvx: "SOUND VOLTEX",
};

function renderGame(card, data) {
  if (!card || data.error) {
    const game = card?.dataset.game || "";
    if (!card) return;
    card.classList.remove("loading");
    card.innerHTML = `
      <div>
        <p class="name">${gameNames[game] || text(game, "Arcade game")}</p>
        <p class="small-title">Stats unavailable</p>
      </div>`;
    return;
  }

  const rating = typeof data.rating === "number" ? data.rating.toPrecision(5) : "N/A";
  card.classList.remove("loading");
  card.innerHTML = `
    <div>
      <p class="name">${text(data.gameName, text(data.game))}</p>
      <p class="small-title">Playcount: ${text(data.playCount, "0")}</p>
      <p class="small-title">Playtime: ${secondsToHms(data.playtime)}</p>
      <br>
      <p class="small-title">Rating: ${rating}</p>
    </div>`;
}

async function hydrateCards() {
  const spotify = document.querySelector('[data-card="spotify"]');
  const discord = document.querySelector('[data-card="discord"]');
  if (spotify) {
    getJson("/spotify").then((data) => renderSpotify(spotify, data)).catch(() => setCardEmpty(spotify));
  }
  if (discord) {
    getJson("/discord").then((data) => renderDiscord(discord, data)).catch(() => setCardEmpty(discord));
  }

  document.querySelectorAll("[data-game]").forEach((card) => {
    getJson(`/tachi/game/${card.dataset.game}`)
      .then((data) => renderGame(card, data))
      .catch(() => setCardEmpty(card));
  });
}

hydrateCards();
