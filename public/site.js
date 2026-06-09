(function () {
  function text(value) {
    return value == null ? "" : String(value);
  }

  function setProjectsOffset() {
    const projects = document.querySelector(".projects");
    if (!projects) return;
    const top = projects.getBoundingClientRect().top + window.scrollY;
    document.documentElement.style.setProperty("--projects-offset", top + "px");
  }

  function secondsToHms(value) {
    const hours = Math.floor(value / 3600);
    const minutes = Math.floor((value % 3600) / 60);
    const h = hours > 0 ? hours + (hours === 1 ? " hour, " : " hours, ") : "";
    const m = minutes > 0 ? minutes + (minutes === 1 ? " minute" : " minutes") : "";
    return h + m;
  }

  function statusColor(status) {
    if (status === "dnd") return "#f23f43";
    if (status === "idle") return "#ca9654";
    if (status === "online") return "#43a25a";
    return "#82838b";
  }

  function statusLabel(status) {
    const labels = {
      dnd: "Do not disturb",
      offline: "Offline",
      online: "Online",
      idle: "Idle",
    };
    return labels[status] || "Offline";
  }

  async function refreshSpotify() {
    const card = document.querySelector("[data-spotify]");
    if (!card) return;

    try {
      const response = await fetch("/spotify");
      const data = await response.json();
      if (!response.ok || data.error || !data.is_playing) {
        card.hidden = true;
        return;
      }

      const artist = (data.item.artists || []).map((item) => item.name).join(", ");
      const duration = Number(data.item.duration_ms || 1);
      const progress = Number(data.progress_ms || 0);
      const width = Math.max(0, Math.min(100, (progress / duration) * 100));

      card.hidden = false;
      card.classList.remove("loading");
      card.innerHTML = "";

      const img = document.createElement("img");
      img.className = "spotify-album";
      img.alt = "Spotify album";
      img.src = data.item.album.images[0].url || "/bear.png";

      const icon = document.createElement("i");
      icon.className = "spotify-icon fa-brands fa-spotify";

      const copy = document.createElement("div");
      copy.className = "card-copy";

      const song = document.createElement("p");
      song.className = "name";
      song.textContent = text(data.item.name);

      const by = document.createElement("p");
      by.className = "small-title";
      by.textContent = artist;

      const timebar = document.createElement("div");
      timebar.className = "timebar";
      const progressBar = document.createElement("div");
      progressBar.className = "progress";
      progressBar.style.width = width + "%";
      timebar.appendChild(progressBar);

      copy.append(song, by, timebar);
      card.append(img, icon, copy);
    } catch (_) {
      card.hidden = true;
    }
  }

  async function refreshDiscord() {
    const card = document.querySelector("[data-discord]");
    if (!card) return;

    try {
      const response = await fetch("/discord");
      const data = await response.json();
      if (!response.ok || data.error || !data.user) {
        card.hidden = true;
        return;
      }

      const user = data.user;
      const avatar = user.id !== "..." && user.avatar
        ? "https://cdn.discordapp.com/avatars/" + user.id + "/" + user.avatar + ".png?size=512"
        : "/bear.png";

      card.hidden = false;
      card.classList.remove("loading");
      card.innerHTML = "";

      const img = document.createElement("img");
      img.className = "discord-avatar";
      img.alt = "Discord avatar";
      img.src = avatar;

      const dot = document.createElement("span");
      dot.className = "status-dot";
      dot.style.background = statusColor(data.status);

      const copy = document.createElement("div");
      copy.className = "card-copy";
      const title = document.createElement("p");
      title.className = "small-title";
      title.textContent = "Discord status";
      const name = document.createElement("p");
      name.className = "name";
      name.textContent = text(user.global_name) + " (@" + text(user.username) + ")";
      const visible = document.createElement("p");
      visible.className = "online-status";
      visible.textContent = statusLabel(data.status);

      copy.append(title, name, visible);
      card.append(img, dot, copy);
    } catch (_) {
      card.hidden = true;
    }
  }

  async function loadGame(card) {
    const game = card.getAttribute("data-game");
    try {
      const response = await fetch("/tachi/game/" + encodeURIComponent(game));
      const data = await response.json();
      card.classList.remove("loading");
      card.innerHTML = "";

      const copy = document.createElement("div");
      copy.className = "card-copy";
      const title = document.createElement("p");
      title.className = "name";
      title.textContent = response.ok && !data.error ? data.gameName : game;
      const count = document.createElement("p");
      count.className = "small-title";
      count.textContent = "Playcount: " + (data.playCount || 0);
      const time = document.createElement("p");
      time.className = "small-title";
      time.textContent = "Playtime: " + secondsToHms(Number(data.playtime || 0) / 1000);
      const breakLine = document.createElement("br");
      const rating = document.createElement("p");
      rating.className = "small-title";
      rating.textContent = "Rating: " + Number(data.rating || 0).toPrecision(5);

      copy.append(title, count, time, breakLine, rating);
      card.append(copy);
    } catch (_) {
      card.classList.remove("loading");
      card.innerHTML = "";
      const copy = document.createElement("div");
      copy.className = "card-copy";
      const title = document.createElement("p");
      title.className = "name";
      title.textContent = text(game);
      const message = document.createElement("p");
      message.className = "small-title";
      message.textContent = "Data unavailable";
      copy.append(title, message);
      card.append(copy);
    }
  }

  function wireLastFmLink() {
    const link = document.querySelector("[data-lastfm-link]");
    if (!link) return;
    const params = new URLSearchParams(window.location.search);
    const uuid = params.get("uuid");
    if (uuid) {
      link.href = "/scrobbler/disconnect?uuid=" + encodeURIComponent(uuid);
      link.innerHTML = "<i class=\"fa-solid fa-link\"></i> Disconnect";
    }
  }

  window.addEventListener("load", function () {
    setProjectsOffset();
    setInterval(setProjectsOffset, 250);
    refreshSpotify();
    refreshDiscord();
    setInterval(refreshSpotify, 1000);
    setInterval(refreshDiscord, 1000);
    wireLastFmLink();
    document.querySelectorAll("[data-game]").forEach(loadGame);
  });
})();
