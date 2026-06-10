from __future__ import annotations

from datetime import date
from html import escape


PROJECTS = [
    {
        "title": "Untitled C++ based rhythm game",
        "banner": "urg.gif",
        "direction": "left",
        "link_desc": "View the source code on GitHub",
        "link": "https://github.com/ItzFireable/cpp-rhythm-game",
        "description": (
            "A project made for Tredu in 2022-2023. Made using SDL2 and SDL_GPU, made in approximately "
            "2-3 months without any prior experience in C++. The game is a rhythm game, where the player "
            "has to hit the correct notes at the correct time as accurately as possible to get as much score "
            "as possible. I did not have a lot of time to implement all the features I wanted, but I am still "
            "proud of the result. The project is also well optimized, although it struggles on NVIDIA GPUs "
            "due to the graphics rendering library used."
        ),
    },
    {
        "title": "Project: Afternight",
        "banner": "afn.png",
        "direction": "right",
        "link_desc": "View the game on Roblox",
        "link": "https://www.roblox.com/games/1234567890/Project-Afternight",
        "description": (
            "This is another Roblox game I worked on, which was also based on Friday Night Funkin'. It was "
            "also a port of Friday Night Funkin', but properly managed and not a super messy codebase. The "
            "project had a non-profit approach, and expanded to other genres, including a lot of popular "
            "musicians within the game. I was one of the owners, and a lead developer, managing backend code, "
            "designing UI and logo and managed the project until start of 2025. It is still in active "
            "development by another team."
        ),
    },
    {
        "title": "Friday Night Bloxxin'",
        "banner": "fnb.png",
        "direction": "left",
        "link_desc": "View the game on Roblox",
        "link": "https://www.roblox.com/games/7603193259/Friday-Night-Bloxxin",
        "description": (
            "This is a Roblox game I worked on due to my previous interest in Friday Night Funkin'. This game "
            "was a port of the game onto Roblox, including most of the popular mods created at the time. It is "
            "also a rhythm game, just like all of these other projects. I was a lead developer and project "
            "manager on this game throughout 2022-2023. Since then this project has since been canceled and "
            "superseded by the next project on this page."
        ),
    },
    {
        "title": "Friday Night Funkin': VS. Camellia",
        "banner": "camellia.jpg",
        "direction": "right",
        "link_desc": "View the mod on GameBanana",
        "link": "https://gamebanana.com/mods/290601",
        "description": (
            "This is a mod made for an indie rhythm game Friday Night Funkin'. It features music from the "
            "Japanese musician Camellia / Cametek, which consists primarily of speedcore / hardcore genre. The "
            "project was made using a platform called Kade Engine, which was the popular tool at the time. I "
            "was the lead developer and main programmer of this project until update 2 in 2022, and left the "
            "team afterwards. It is currently being maintained by another team."
        ),
    },
]

ARCADE_GAMES = ["chunithm", "maimai", "wacca", "ongeki", "jubeat", "sdvx"]


def _age() -> int:
    today = date.today()
    birthday = date(2004, 7, 20)
    return today.year - birthday.year - ((today.month, today.day) < (birthday.month, birthday.day))


def layout(title: str, content: str, *, active: str = "/") -> str:
    home_class = "active" if active == "/" else ""
    arcade_class = "active" if active == "/arcade" else ""
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(title)}</title>
    <link rel="icon" href="/logo.png">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/7.0.0/css/all.min.css" crossorigin="anonymous" referrerpolicy="no-referrer">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/devicon.min.css">
    <link rel="stylesheet" href="/static/site.css?v=python-rewrite">
  </head>
  <body>
    <nav class="bar">
      <div class="brand">
        <img src="/logo.png" class="brand-icon" alt="Website icon">
        <p class="brand-title">Fireable</p>
      </div>
      <div class="links">
        <a class="{home_class}" href="/"><span>Home</span></a>
        <a class="{arcade_class}" href="/arcade"><span>Arcade</span></a>
      </div>
      <div class="social">
        <a aria-label="GitHub" href="https://github.com/ItzFireable"><i class="fa-brands fa-github"></i></a>
        <a aria-label="Twitter" href="https://twitter.com/Fireable__"><i class="fa-brands fa-twitter"></i></a>
        <a aria-label="Discord" href="https://discord.com/users/329152844261490689"><i class="fa-brands fa-discord"></i></a>
      </div>
    </nav>
    <main>{content}</main>
    <footer class="footer"><p>&copy; 2026 Fireable, All rights reserved</p></footer>
    <script src="/static/site.js?v=python-rewrite"></script>
  </body>
</html>"""


def skill(icon: str | None, title: str) -> str:
    icon_html = f'<i class="skill-icon devicon-{escape(icon)}-plain"></i>' if icon else ""
    return f'<div class="skill">{icon_html}<p>{escape(title)}</p></div>'


def project_banner(project: dict[str, str]) -> str:
    direction = escape(project["direction"])
    return f"""
<article class="project {direction}">
  <img src="/{escape(project["banner"])}" class="project-image" alt="Project banner">
  <h1 class="text-{direction}">{escape(project["title"])}</h1>
  <p class="description text-{direction}">{escape(project["description"])}</p>
  <a href="{escape(project["link"])}" class="link">{escape(project["link_desc"])}</a>
</article>"""


def home_page() -> str:
    projects = "\n".join(project_banner(project) for project in PROJECTS)
    content = f"""
<img src="/kimi_pngtuber_ver.png" class="banner blur" alt="Banner image">
<img src="/kimi_pngtuber_ver.png" class="banner" alt="Banner image">
<section class="intro">
  <h1>Hello!</h1>
  <p>I'm <a class="display">Kimi</a>, also known as Fireable.</p>
  <p>I'm a young developer from Finland, with years of experience in various programming languages and frameworks.</p>
  <p>I primarily work in game development, focusing on creating engaging and immersive experiences.<br>I also have a passion for web development and enjoy building interactive web applications.</p>
  <p>Feel free to reach out to me, and check out my work below.</p>
</section>
<section class="group group-row cards">
  <div class="skill-stack">
    <div class="skill-row">
      {skill("python", "Python (App Server)")}
      {skill(None, "HTML/CSS (Frontend)")}
    </div>
    <div class="skill-row wrap">
      {skill("cplusplus", "C++")}
      {skill("csharp", "C#")}
      {skill("lua", "Lua")}
      {skill("haxe", "Haxe")}
      {skill("javascript", "JS")}
      {skill("typescript", "TS")}
      {skill("rust", "Rust")}
    </div>
  </div>
  <section class="info-card">
    <p class="name">{_age()} years old</p>
    <p class="small-title">Non-binary (they/them)</p>
    <p class="small-title">i use arch btw <i class="devicon-archlinux-plain"></i></p>
  </section>
  <section class="status-card loading" data-card="spotify"><div class="loader"></div></section>
  <section class="status-card loading" data-card="discord"><div class="loader"></div></section>
</section>
<section class="group projects">{projects}</section>"""
    return layout("Fireable", content, active="/")


def arcade_page(query: str = "") -> str:
    uuid = ""
    if query:
        from urllib.parse import parse_qs

        uuid = parse_qs(query).get("uuid", [""])[0]

    action = (
        f'<a href="/scrobbler/disconnect?uuid={escape(uuid)}" class="connect-btn"><i class="fa-solid fa-link"></i> Disconnect</a>'
        if uuid
        else '<a href="/scrobbler/connect/tachi" class="connect-btn"><i class="fa-solid fa-link"></i> Login with Kamaitachi</a>'
    )
    games = "\n".join(f'<section class="game-card loading" data-game="{escape(game)}"><div class="loader"></div></section>' for game in ARCADE_GAMES)
    content = f"""
<section class="arcade-main">
  <div class="intro">
    <p>I also play various different rhythm games, and got years of experience in them.<br>This page has information about my rhythm game experience, and has some additional, still functional projects for them.</p>
    <p>If any of them stop working, feel free to hit up my Discord! I will try to keep them up.</p>
  </div>
  <div class="group group-row arcade-layout">
    <article class="project left lastfm-card">
      <img src="/chuni.png" class="project-image" alt="Project banner">
      <h1 class="text-left">Kamaitachi Last.fm Sync</h1>
      <p class="description text-left">Syncs all the songs possible from Kamaitachi into Last.fm, based on your plays.<br><br>Should be automatic after initial setup, I cannot guarantee this will work forever!</p>
      <div class="connect-box">{action}</div>
    </article>
    <div class="game-grid">{games}</div>
  </div>
</section>"""
    return layout("Fireable - Arcade", content, active="/arcade")


def not_found_page() -> str:
    content = """
<section class="not-found">
  <h1>404 - Not Found</h1>
  <p>The page you are looking for does not exist.</p>
</section>"""
    return layout("Fireable - Not Found", content)


def simple_message_page(title: str, message: str) -> str:
    content = f"""
<section class="not-found">
  <h1>{escape(title)}</h1>
  <p>{escape(message)}</p>
</section>"""
    return layout(f"Fireable - {title}", content)
