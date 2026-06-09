#include <algorithm>
#include <array>
#include <chrono>
#include <cctype>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <string_view>
#include <vector>

#ifdef _WIN32
#define NOMINMAX
#include <winsock2.h>
#include <ws2tcpip.h>
using socket_handle = SOCKET;
constexpr socket_handle invalid_socket_handle = INVALID_SOCKET;
#else
#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>
using socket_handle = int;
constexpr socket_handle invalid_socket_handle = -1;
#endif

namespace {

struct Response {
  int status = 200;
  std::string type = "text/html; charset=utf-8";
  std::string body;
  std::map<std::string, std::string> headers;
};

struct Project {
  std::string title;
  std::string banner;
  std::string side;
  std::string link_text;
  std::string link;
  std::string description;
};

const std::vector<Project> projects = {
    {
        "Untitled C++ based rhythm game",
        "urg.gif",
        "left",
        "View the source code on GitHub",
        "https://github.com/ItzFireable/cpp-rhythm-game",
        "A project made for Tredu in 2022-2023. Made using SDL2 and SDL_GPU, made in approximately 2-3 months without any prior experience in C++. The game is a rhythm game, where the player has to hit the correct notes at the correct time as accurately as possible to get as much score as possible. I did not have a lot of time to implement all the features I wanted, but I am still proud of the result. The project is also well optimized, although it struggles on NVIDIA GPUs due to the graphics rendering library used.",
    },
    {
        "Project: Afternight",
        "afn.png",
        "right",
        "View the game on Roblox",
        "https://www.roblox.com/games/1234567890/Project-Afternight",
        "This is another Roblox game I worked on, which was also based on Friday Night Funkin'. It was also a port of Friday Night Funkin', but properly managed and not a super messy codebase. The project had a non-profit approach, and expanded to other genres, including a lot of popular musicians within the game. I was one of the owners, and a lead developer, managing backend code, designing UI and logo and managed the project until start of 2025. It is still in active development by another team.",
    },
    {
        "Friday Night Bloxxin'",
        "fnb.png",
        "left",
        "View the game on Roblox",
        "https://www.roblox.com/games/7603193259/Friday-Night-Bloxxin",
        "This is a Roblox game I worked on due to my previous interest in Friday Night Funkin'. This game was a port of the game onto Roblox, including most of the popular mods created at the time. It is also a rhythm game, just like all of these other projects. I was a lead developer and project manager on this game throughout 2022-2023. Since then this project has since been canceled and superseded by the next project on this page.",
    },
    {
        "Friday Night Funkin': VS. Camellia",
        "camellia.jpg",
        "right",
        "View the mod on GameBanana",
        "https://gamebanana.com/mods/290601",
        "This is a mod made for an indie rhythm game Friday Night Funkin'. It features music from the Japanese musician Camellia / Cametek, which consists primarily of speedcore / hardcore genre. The project was made using a platform called Kade Engine, which was the popular tool at the time. I was the lead developer and main programmer of this project until update 2 in 2022, and left the team afterwards. It is currently being maintained by another team.",
    },
};

std::string get_env(const std::string &name, const std::string &fallback = "") {
#ifdef _WIN32
  char *value = nullptr;
  std::size_t size = 0;
  if (_dupenv_s(&value, &size, name.c_str()) != 0 || value == nullptr) {
    return fallback;
  }
  std::string result(value);
  std::free(value);
  return result;
#else
  const char *value = std::getenv(name.c_str());
  return value == nullptr ? fallback : std::string(value);
#endif
}

int get_port() {
  const std::string value = get_env("PORT", "3000");
  try {
    const int port = std::stoi(value);
    return port > 0 && port < 65536 ? port : 3000;
  } catch (...) {
    return 3000;
  }
}

std::filesystem::path public_root() {
  return std::filesystem::current_path() / "public";
}

std::string html_escape(std::string_view input) {
  std::string out;
  out.reserve(input.size());
  for (char ch : input) {
    switch (ch) {
    case '&':
      out += "&amp;";
      break;
    case '<':
      out += "&lt;";
      break;
    case '>':
      out += "&gt;";
      break;
    case '"':
      out += "&quot;";
      break;
    case '\'':
      out += "&#39;";
      break;
    default:
      out += ch;
      break;
    }
  }
  return out;
}

std::string json_escape(std::string_view input) {
  std::string out;
  out.reserve(input.size() + 8);
  for (unsigned char ch : input) {
    switch (ch) {
    case '"':
      out += "\\\"";
      break;
    case '\\':
      out += "\\\\";
      break;
    case '\b':
      out += "\\b";
      break;
    case '\f':
      out += "\\f";
      break;
    case '\n':
      out += "\\n";
      break;
    case '\r':
      out += "\\r";
      break;
    case '\t':
      out += "\\t";
      break;
    default:
      if (ch < 0x20) {
        out += "\\u00";
        static constexpr char hex[] = "0123456789abcdef";
        out += hex[ch >> 4];
        out += hex[ch & 0x0f];
      } else {
        out += static_cast<char>(ch);
      }
      break;
    }
  }
  return out;
}

std::string status_text(int status) {
  switch (status) {
  case 200:
    return "OK";
  case 302:
    return "Found";
  case 400:
    return "Bad Request";
  case 404:
    return "Not Found";
  case 405:
    return "Method Not Allowed";
  case 503:
    return "Service Unavailable";
  default:
    return "OK";
  }
}

std::string mime_type(const std::filesystem::path &path) {
  const std::string ext = path.extension().string();
  if (ext == ".css") return "text/css; charset=utf-8";
  if (ext == ".js") return "application/javascript; charset=utf-8";
  if (ext == ".png") return "image/png";
  if (ext == ".jpg" || ext == ".jpeg") return "image/jpeg";
  if (ext == ".gif") return "image/gif";
  if (ext == ".svg") return "image/svg+xml";
  if (ext == ".ico") return "image/x-icon";
  return "application/octet-stream";
}

std::string read_file(const std::filesystem::path &path) {
  std::ifstream file(path, std::ios::binary);
  if (!file) return {};
  std::ostringstream contents;
  contents << file.rdbuf();
  return contents.str();
}

std::string strip_query(std::string path) {
  const std::size_t pos = path.find('?');
  if (pos != std::string::npos) {
    path.resize(pos);
  }
  return path;
}

std::string url_decode(std::string_view input) {
  std::string out;
  out.reserve(input.size());
  for (std::size_t i = 0; i < input.size(); ++i) {
    if (input[i] == '%' && i + 2 < input.size()) {
      const char a = input[i + 1];
      const char b = input[i + 2];
      if (std::isxdigit(static_cast<unsigned char>(a)) &&
          std::isxdigit(static_cast<unsigned char>(b))) {
        const auto hex_value = [](char ch) {
          if (ch >= '0' && ch <= '9') return ch - '0';
          ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
          return ch - 'a' + 10;
        };
        out += static_cast<char>((hex_value(a) << 4) + hex_value(b));
        i += 2;
        continue;
      }
    }
    out += input[i] == '+' ? ' ' : input[i];
  }
  return out;
}

std::string upper_token(std::string value) {
  std::string out;
  out.reserve(value.size());
  for (char ch : value) {
    if (std::isalnum(static_cast<unsigned char>(ch))) {
      out += static_cast<char>(std::toupper(static_cast<unsigned char>(ch)));
    } else {
      out += '_';
    }
  }
  return out;
}

int current_age() {
  const auto now = std::chrono::system_clock::now();
  const std::time_t raw = std::chrono::system_clock::to_time_t(now);
  std::tm local{};
#ifdef _WIN32
  localtime_s(&local, &raw);
#else
  localtime_r(&raw, &local);
#endif
  int age = (local.tm_year + 1900) - 2004;
  const int month = local.tm_mon + 1;
  const int day = local.tm_mday;
  if (month < 7 || (month == 7 && day < 20)) {
    --age;
  }
  return age;
}

std::string nav() {
  return R"(
    <header class="bar">
      <div class="info-brand">
        <img src="/logo.png" class="site-icon" alt="Website icon" />
        <p class="site-title">Fireable</p>
      </div>
      <nav class="links" aria-label="Main navigation">
        <a href="/"><span>Home</span></a>
        <a href="/arcade"><span>Arcade</span></a>
      </nav>
      <div class="social">
        <a href="https://github.com/ItzFireable" aria-label="GitHub"><i class="fa-brands fa-github"></i></a>
        <a href="https://twitter.com/Fireable__" aria-label="Twitter"><i class="fa-brands fa-twitter"></i></a>
        <a href="https://discord.com/users/329152844261490689" aria-label="Discord"><i class="fa-brands fa-discord"></i></a>
      </div>
    </header>
  )";
}

std::string shell(const std::string &title, const std::string &body) {
  std::ostringstream html;
  html << "<!doctype html>\n"
       << "<html lang=\"en\">\n"
       << "<head>\n"
       << "  <meta charset=\"UTF-8\" />\n"
       << "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />\n"
       << "  <link rel=\"icon\" type=\"image/png\" href=\"/logo.png\" />\n"
       << "  <title>" << html_escape(title) << "</title>\n"
       << "  <link rel=\"preconnect\" href=\"https://fonts.googleapis.com\" />\n"
       << "  <link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin />\n"
       << "  <link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Google+Sans+Code:ital,wght@0,300..800;1,300..800&display=swap\" />\n"
       << "  <link rel=\"stylesheet\" href=\"https://cdnjs.cloudflare.com/ajax/libs/font-awesome/7.0.0/css/all.min.css\" integrity=\"sha512-DxV+EoADOkOygM4IR9yXP8Sb2qwgidEmeqAEmDKIOfPRQZOWbXCzLC6vjbZyy0vPisbH2SyW27+ddLVCN+OMzQ==\" crossorigin=\"anonymous\" referrerpolicy=\"no-referrer\" />\n"
       << "  <link rel=\"stylesheet\" href=\"https://cdn.jsdelivr.net/gh/devicons/devicon@latest/devicon.min.css\" />\n"
       << "  <link rel=\"stylesheet\" href=\"/site.css\" />\n"
       << "</head>\n"
       << "<body>\n"
       << nav() << "\n"
       << body << "\n"
       << "  <footer class=\"footer\"><p>(c) 2026 Fireable, All rights reserved</p></footer>\n"
       << "  <script src=\"/site.js\" defer></script>\n"
       << "</body>\n"
       << "</html>\n";
  return html.str();
}

std::string skill_card(const std::string &title, const std::string &icon = "") {
  std::ostringstream html;
  html << "<div class=\"skill\">";
  if (!icon.empty()) {
    html << "<i class=\"icon devicon-" << html_escape(icon) << "-plain\"></i>";
  }
  html << "<p class=\"skill-title\">" << html_escape(title) << "</p></div>";
  return html.str();
}

std::string project_card(const Project &project) {
  std::ostringstream html;
  html << "<article class=\"project " << html_escape(project.side) << "\">"
       << "<img src=\"/" << html_escape(project.banner) << "\" class=\"project-banner\" alt=\"Project banner\" />"
       << "<h1 class=\"title text-" << html_escape(project.side) << "\">" << html_escape(project.title) << "</h1>"
       << "<p class=\"description text-" << html_escape(project.side) << "\">" << html_escape(project.description) << "</p>"
       << "<a href=\"" << html_escape(project.link) << "\" class=\"link\">" << html_escape(project.link_text) << "</a>"
       << "</article>";
  return html.str();
}

std::string home_body() {
  std::ostringstream html;
  html << "<main>"
       << "<img src=\"/kimi_pngtuber_ver.png\" class=\"banner blur\" alt=\"Banner image\" />"
       << "<img src=\"/kimi_pngtuber_ver.png\" class=\"banner\" alt=\"Banner image\" />"
       << "<section class=\"intro\">"
       << "<h1>Hello!</h1>"
       << "<p>I'm <a class=\"display\">Kimi</a>, also known as Fireable.</p>"
       << "<p>I'm a young developer from Finland, with years of experience in various programming languages and frameworks.</p>"
       << "<p>I primarily work in game development, focusing on creating engaging and immersive experiences.<br />I also have a passion for web development and enjoy building interactive web applications.</p>"
       << "<p>Feel free to reach out to me, and check out my work below.</p>"
       << "</section>"
       << "<section class=\"group group-row\" aria-label=\"Information cards\">"
       << "<div class=\"skill-stack\">"
       << "<div class=\"skill-row\">" << skill_card("Vite + Vue (Frontend)", "vite") << skill_card("Elysia (Backend)") << "</div>"
       << "<div class=\"skill-row wrap\">" << skill_card("C++", "cplusplus") << skill_card("C#", "csharp") << skill_card("Lua", "lua") << skill_card("Haxe", "haxe") << skill_card("JS", "javascript") << skill_card("TS", "typescript") << skill_card("Rust", "rust") << "</div>"
       << "</div>"
       << "<div class=\"base-card info-card\"><div class=\"info-text\"><p class=\"name\">" << current_age() << " years old</p>"
       << "<p class=\"small-title\">Non-binary (they/them)</p><p class=\"small-title\">i use arch btw <i class=\"devicon-archlinux-plain\"></i></p></div></div>"
       << "<div class=\"base-card loading\" data-spotify><div class=\"loader\"></div></div>"
       << "<div class=\"base-card loading\" data-discord><div class=\"loader\"></div></div>"
       << "</section><section class=\"group projects\" aria-label=\"Projects\">";
  for (const auto &project : projects) {
    html << project_card(project);
  }
  html << "</section></main>";
  return html.str();
}

std::string arcade_body() {
  const std::array<std::string, 6> games = {"chunithm", "maimai", "wacca", "ongeki", "jubeat", "sdvx"};
  std::ostringstream html;
  html << "<main class=\"arcade-main\">"
       << "<section class=\"intro\">"
       << "<p>I also play various different rhythm games, and got years of experience in them.<br />This page has information about my rhythm game experience, and has some additional, still functional projects for them.</p>"
       << "<p>If any of them stop working, feel free to hit up my Discord! I will try to keep them up.</p>"
       << "</section><section class=\"group group-row arcade-row\">"
       << "<article class=\"project left lastfm-card\"><img src=\"/chuni.png\" class=\"project-banner\" alt=\"Project banner\" />"
       << "<h1 class=\"title text-left\">Kamaitachi Last.fm Sync</h1>"
       << "<p class=\"description text-left\">Syncs all the songs possible from Kamaitachi into Last.fm, based on your plays.<br /><br />Should be automatic after initial setup, I cannot guarantee this will work forever!</p>"
       << "<div class=\"box\"><a href=\"/scrobbler/connect/tachi\" class=\"connect-btn\" data-lastfm-link><i class=\"fa-solid fa-link\"></i> Login with Kamaitachi</a></div>"
       << "</article><div class=\"game-grid\">";
  for (const auto &game : games) {
    html << "<article class=\"base-card game-card loading\" data-game=\"" << game << "\"><div class=\"loader\"></div></article>";
  }
  html << "</div></section></main>";
  return html.str();
}

std::string not_found_body() {
  return R"(<main class="not-found"><h1>404 - Not Found</h1><p>The page you are looking for does not exist.</p></main>)";
}

Response html_page(const std::string &title, const std::string &body, int status = 200) {
  return Response{status, "text/html; charset=utf-8", shell(title, body), {}};
}

Response json_response(const std::string &body, int status = 200) {
  Response response{status, "application/json; charset=utf-8", body, {}};
  response.headers["Access-Control-Allow-Origin"] = "*";
  return response;
}

Response json_error(const std::string &message, int status = 503) {
  return json_response("{\"error\":\"" + json_escape(message) + "\"}", status);
}

std::vector<std::string> split_artists(const std::string &artists) {
  std::vector<std::string> values;
  std::string current;
  for (char ch : artists) {
    if (ch == ',') {
      if (!current.empty()) values.push_back(current);
      current.clear();
    } else {
      current += ch;
    }
  }
  if (!current.empty()) values.push_back(current);
  for (auto &value : values) {
    value.erase(value.begin(), std::find_if(value.begin(), value.end(), [](unsigned char ch) { return !std::isspace(ch); }));
    value.erase(std::find_if(value.rbegin(), value.rend(), [](unsigned char ch) { return !std::isspace(ch); }).base(), value.end());
  }
  return values;
}

Response spotify_api() {
  const std::string song = get_env("SPOTIFY_TRACK_NAME");
  if (song.empty()) {
    return json_error("Spotify currently playing data is not available.");
  }

  const std::vector<std::string> artists = split_artists(get_env("SPOTIFY_ARTISTS", "Unknown Artist"));
  std::ostringstream artist_json;
  for (std::size_t i = 0; i < artists.size(); ++i) {
    if (i > 0) artist_json << ",";
    artist_json << "{\"name\":\"" << json_escape(artists[i]) << "\"}";
  }

  const std::string image = get_env("SPOTIFY_ALBUM_IMAGE_URL", "/bear.png");
  const std::string is_playing = get_env("SPOTIFY_IS_PLAYING", "true");
  const std::string duration = get_env("SPOTIFY_DURATION_MS", "180000");
  const std::string progress = get_env("SPOTIFY_PROGRESS_MS", "0");

  std::ostringstream json;
  json << "{\"is_playing\":" << (is_playing == "false" ? "false" : "true")
       << ",\"progress_ms\":" << progress
       << ",\"item\":{\"id\":\"manual-current-track\",\"name\":\"" << json_escape(song)
       << "\",\"duration_ms\":" << duration
       << ",\"album\":{\"images\":[{\"url\":\"" << json_escape(image) << "\"}]},"
       << "\"artists\":[" << artist_json.str() << "]}}";
  return json_response(json.str());
}

Response discord_api() {
  const std::string display = get_env("DISCORD_GLOBAL_NAME");
  const std::string username = get_env("DISCORD_USERNAME");
  if (display.empty() || username.empty()) {
    return json_error("Discord user data is not available.");
  }

  std::ostringstream json;
  json << "{\"status\":\"" << json_escape(get_env("DISCORD_STATUS", "offline")) << "\","
       << "\"user\":{\"id\":\"" << json_escape(get_env("DISCORD_USER_ID", "...")) << "\","
       << "\"avatar\":\"" << json_escape(get_env("DISCORD_AVATAR")) << "\","
       << "\"global_name\":\"" << json_escape(display) << "\","
       << "\"username\":\"" << json_escape(username) << "\"}}";
  return json_response(json.str());
}

Response tachi_game_api(const std::string &game) {
  const std::string key = "TACHI_" + upper_token(game);
  const std::string name = get_env(key + "_NAME");
  if (name.empty()) {
    return json_error("Game data is not available.");
  }

  std::ostringstream json;
  json << "{\"gameName\":\"" << json_escape(name) << "\","
       << "\"playCount\":" << get_env(key + "_PLAYCOUNT", "0") << ","
       << "\"playtime\":" << get_env(key + "_PLAYTIME_MS", "0") << ","
       << "\"rating\":" << get_env(key + "_RATING", "0") << "}";
  return json_response(json.str());
}

Response scrobbler_connect() {
  const std::string redirect = get_env("TACHI_CONNECT_URL");
  if (!redirect.empty()) {
    Response response{302, "text/plain; charset=utf-8", "", {}};
    response.headers["Location"] = redirect;
    return response;
  }
  return Response{503, "text/plain; charset=utf-8", "Tachi scrobbler connection is not configured.\n", {}};
}

Response scrobbler_disconnect() {
  const std::string redirect = get_env("TACHI_DISCONNECT_URL");
  if (!redirect.empty()) {
    Response response{302, "text/plain; charset=utf-8", "", {}};
    response.headers["Location"] = redirect;
    return response;
  }
  return Response{503, "text/plain; charset=utf-8", "Tachi scrobbler disconnect is not configured.\n", {}};
}

Response static_file(const std::string &url_path) {
  std::string decoded = url_decode(strip_query(url_path));
  while (!decoded.empty() && decoded.front() == '/') {
    decoded.erase(decoded.begin());
  }
  if (decoded.empty() || decoded.find("..") != std::string::npos) {
    return Response{404, "text/plain; charset=utf-8", "Not found\n", {}};
  }

  const std::filesystem::path root = public_root().lexically_normal();
  const std::filesystem::path path = (root / decoded).lexically_normal();
  if (path.native().find(root.native()) != 0 || !std::filesystem::is_regular_file(path)) {
    return Response{404, "text/plain; charset=utf-8", "Not found\n", {}};
  }

  return Response{200, mime_type(path), read_file(path), {}};
}

Response route(const std::string &method, const std::string &raw_path) {
  if (method != "GET" && method != "HEAD") {
    return Response{405, "text/plain; charset=utf-8", "Method not allowed\n", {}};
  }

  const std::string path = strip_query(raw_path);
  if (path == "/" || path.empty()) return html_page("Fireable", home_body());
  if (path == "/arcade") return html_page("Fireable - Arcade", arcade_body());
  if (path == "/discord") return discord_api();
  if (path == "/spotify") return spotify_api();
  if (path.rfind("/tachi/game/", 0) == 0) {
    return tachi_game_api(url_decode(path.substr(std::string("/tachi/game/").size())));
  }
  if (path == "/scrobbler/connect/tachi") return scrobbler_connect();
  if (path == "/scrobbler/disconnect") return scrobbler_disconnect();

  Response asset = static_file(raw_path);
  if (asset.status == 200) return asset;
  return html_page("Fireable - Not Found", not_found_body(), 404);
}

std::string serialize_response(Response response, bool head_only) {
  if (head_only) response.body.clear();

  std::ostringstream out;
  out << "HTTP/1.1 " << response.status << " " << status_text(response.status) << "\r\n";
  out << "Content-Type: " << response.type << "\r\n";
  out << "Content-Length: " << response.body.size() << "\r\n";
  out << "Connection: close\r\n";
  for (const auto &[key, value] : response.headers) {
    out << key << ": " << value << "\r\n";
  }
  out << "\r\n" << response.body;
  return out.str();
}

void close_socket(socket_handle socket) {
#ifdef _WIN32
  closesocket(socket);
#else
  close(socket);
#endif
}

bool send_all(socket_handle socket, const std::string &payload) {
  const char *data = payload.data();
  std::size_t remaining = payload.size();
  while (remaining > 0) {
#ifdef _WIN32
    const int sent = send(socket, data, static_cast<int>(remaining), 0);
#else
    const ssize_t sent = send(socket, data, remaining, 0);
#endif
    if (sent <= 0) return false;
    data += sent;
    remaining -= static_cast<std::size_t>(sent);
  }
  return true;
}

std::string read_request(socket_handle client) {
  std::string request;
  std::array<char, 4096> buffer{};
  while (request.find("\r\n\r\n") == std::string::npos && request.size() < 16384) {
#ifdef _WIN32
    const int received = recv(client, buffer.data(), static_cast<int>(buffer.size()), 0);
#else
    const ssize_t received = recv(client, buffer.data(), buffer.size(), 0);
#endif
    if (received <= 0) break;
    request.append(buffer.data(), static_cast<std::size_t>(received));
  }
  return request;
}

void handle_client(socket_handle client) {
  const std::string request = read_request(client);
  std::istringstream stream(request);
  std::string method;
  std::string path;
  std::string version;
  stream >> method >> path >> version;

  Response response;
  if (method.empty() || path.empty()) {
    response = Response{400, "text/plain; charset=utf-8", "Bad request\n", {}};
  } else {
    response = route(method, path);
  }

  const std::string payload = serialize_response(response, method == "HEAD");
  send_all(client, payload);
  close_socket(client);
}

socket_handle make_server_socket(int port) {
  socket_handle server = socket(AF_INET, SOCK_STREAM, 0);
  if (server == invalid_socket_handle) return invalid_socket_handle;

  int yes = 1;
#ifdef _WIN32
  setsockopt(server, SOL_SOCKET, SO_REUSEADDR, reinterpret_cast<const char *>(&yes), sizeof(yes));
#else
  setsockopt(server, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof(yes));
#endif

  sockaddr_in address{};
  address.sin_family = AF_INET;
  address.sin_addr.s_addr = htonl(INADDR_ANY);
  address.sin_port = htons(static_cast<uint16_t>(port));

  if (bind(server, reinterpret_cast<sockaddr *>(&address), sizeof(address)) != 0) {
    close_socket(server);
    return invalid_socket_handle;
  }
  if (listen(server, 16) != 0) {
    close_socket(server);
    return invalid_socket_handle;
  }
  return server;
}

} // namespace

int main() {
#ifdef _WIN32
  WSADATA data{};
  if (WSAStartup(MAKEWORD(2, 2), &data) != 0) {
    std::cerr << "Failed to initialize Windows sockets\n";
    return 1;
  }
#endif

  const int port = get_port();
  socket_handle server = make_server_socket(port);
  if (server == invalid_socket_handle) {
    std::cerr << "Failed to listen on port " << port << "\n";
#ifdef _WIN32
    WSACleanup();
#endif
    return 1;
  }

  std::cout << "Server is running on http://localhost:" << port << "\n";
  while (true) {
    sockaddr_in client_address{};
#ifdef _WIN32
    int client_length = sizeof(client_address);
#else
    socklen_t client_length = sizeof(client_address);
#endif
    socket_handle client = accept(server, reinterpret_cast<sockaddr *>(&client_address), &client_length);
    if (client == invalid_socket_handle) continue;
    handle_client(client);
  }
}
