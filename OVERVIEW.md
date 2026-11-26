# Architektur-Übersicht: Example Home Assistant Add-on

Dieses Dokument beschreibt **vollständig**, was in diesem Repository steckt: ein
Home-Assistant-Add-on (Blueprint) mit FastAPI-Backend und React-Frontend, das über
den Home-Assistant-Ingress in der HA-Seitenleiste läuft.

Zielgruppe: Entwickler und KI-Agenten, die das Template verstehen, erweitern oder
als Basis für ein eigenes Add-on kopieren wollen.

---

## 1. Was ist das? (Kurzfassung)

| | |
|---|---|
| **Typ** | Home-Assistant-Add-on (Third-Party, eigenes Repository) |
| **Slug** | `example` |
| **Version** | `1.3.0` (siehe `example/config.yaml`) |
| **Architekturen** | `aarch64`, `amd64` |
| **Backend** | Python 3.12 / FastAPI / Uvicorn / aiohttp, Port `8000` |
| **Frontend** | React 19 / TypeScript 6 / Vite 8 / Ant Design 6 / Zustand / Axios |
| **Prozess-Supervision** | s6-overlay **v3** (`/etc/s6-overlay/s6-rc.d/example/`) |
| **UI-Integration** | Home-Assistant **Ingress** (`ingress: true`, `ingress_port: 8000`, `ingress_entry: /`) |
| **Home-Assistant-Zugriff** | `homeassistant_api: true` (Core-API/WebSocket), `hassio_api: true` (Supervisor-API, Rolle `admin`) |
| **Basis-Image** | `ghcr.io/home-assistant/base:3.23` (Alpine, Python 3.12) |
| **Lizenz** | EUPL-1.2 |

Das Add-on ist ein **Blueprint**: die Logik ist bewusst minimal gehalten und dient als
Ausgangspunkt. Die Stellen, an denen echte HA-Anbindung fehlt, sind unten explizit
als „Platzhalter" markiert.

---

## 2. Architektur im Überblick

```
Home Assistant Core  (Zielsystem)
        │
        │  HTTP + WebSocket
        ▼
Home Assistant Supervisor  (Ingress-Reverse-Proxy)
        │  /api/hassio_ingress/<token>/  →  /  (Prefix wird entfernt)
        ▼
┌──────────────────────── Add-on-Container ────────────────────────┐
│  s6-overlay v3                                                     │
│    └── service "example"  →  python3 main.py (Uvicorn, :8000)     │
│                                                                   │
│  FastAPI                                                           │
│    ├── Middleware PathNormalizationMiddleware (Doppel-Slashes)     │
│    ├── /api/*        (APIRouter, Prefix /api)                      │
│    ├── /health       (Healthcheck, auch Docker-HEALTHCHECK)        │
│    ├── /ws           (WebSocket, Bridge Browser → HA)              │
│    └── /             (Mount: SPAStaticFiles → frontend/dist)       │
│                                                                   │
│  HAClient (aiohttp)  ──►  ws://supervisor/core/websocket           │
│                          Token: $SUPERVISOR_TOKEN                  │
└───────────────────────────────────────────────────────────────────┘
        ▲
        │  statische Dateien (index.html + gehashte Assets)
┌───────┴──────── React-SPA (im selben Container) ───────────────────┐
│  Browser <iframe>  →  /api/hassio_ingress/<token>/               │
│    ├── src/main.tsx     HashRouter + ErrorBoundary                │
│    ├── src/App.tsx      AntD-Layout (HeaderBar, Dashboard)         │
│    ├── src/api/client.ts  Axios (Ingress-aware) + WebSocket-Check │
│    ├── src/store/ha.ts    Zustand (Status, Entities, Connection)  │
│    ├── src/hooks/useWebSocket.ts  Verbindung + Reconnect-Backoff   │
│    └── src/components/    HeaderBar, Dashboard                    │
└───────────────────────────────────────────────────────────────────┘
```

### Request-Flow im Detail

1. Der Nutzer öffnet in HA **Settings → Add-ons → Example Dashboard**.
2. Der Supervisor liefert die Seite unter `/api/hassio_ingress/<token>/` aus und
   entfernt den Prefix, bevor er an den Add-on-Container weiterleitet.
3. Der Browser lädt `index.html` und die gehashten Assets. Wegen `base: "./"` im
   Vite-Config sind **alle** Pfade relativ — sonst 404 im Ingress-Iframe.
4. Die SPA fragt `GET <ingress-prefix>/api/status` ab; der Axios-Client hängt den
   Prefix automatisch an (`window.location.pathname`).
5. Echtzeitdaten laufen über `wss://<host><ingress-prefix>/ws`; das Backend leitet
   Nachrichten an den HA-Core-WebSocket weiter.

---

## 3. Verzeichnisstruktur

```
ha-addons-example/                  ← Repository-Root (Add-on-Repository)
├── example/                         ← DAS ADD-ON (Slug "example")
│   ├── config.yaml                  ← Manifest: Name, Slug, Version, Ingress, Optionen
│   ├── Dockerfile                   ← Multi-Stage-Build (Node → Alpine/Python)
│   ├── .dockerignore
│   ├── apparmor.txt                 ← AppArmor-Profil "example"
│   ├── CHANGELOG.md                 ← Release-Notizen (Version oben)
│   ├── DOCS.md                      ← Add-on-Dokumentation (für HA-Nutzer)
│   ├── README.md                    ← Add-on-Beschreibung (in HA angezeigt)
│   ├── icon.png / logo.png
│   ├── translations/en.yaml
│   ├── rootfs/etc/s6-overlay/
│   │   ├── s6-rc.d/example/{run,finish,type}      ← Service (longrun)
│   │   └── user-bundles.d/user/contents.d/example ← Service aktivieren
│   ├── backend/
│   │   ├── main.py                  ← FastAPI-App, Middleware, WebSocket, SPA-Mount
│   │   ├── app/
│   │   │   ├── router.py            ← REST-Routen (Prefix /api)
│   │   │   ├── models.py            ← Pydantic-Modelle
│   │   │   ├── ha_client.py         ← WebSocket-Client zu Home Assistant
│   │   │   └── __init__.py
│   │   ├── requirements.txt         ← gepinnte Prod-Abhängigkeiten (==)
│   │   ├── requirements-dev.txt     ← ruff>=0.15.14
│   │   └── pyproject.toml           ← Ruff-Konfiguration (line-length 100)
│   └── frontend/
│       ├── package.json / package-lock.json
│       ├── vite.config.ts           ← base "./", Dev-Proxy, Alias "@"→src
│       ├── tsconfig.json / tsconfig.node.json
│       ├── biome.json               ← Lint + Format (ersetzt ESLint/Prettier)
│       ├── index.html
│       └── src/
│           ├── main.tsx             ← Einstieg (HashRouter, ErrorBoundary)
│           ├── App.tsx              ← AntD-Layout
│           ├── App.css
│           ├── api/client.ts        ← Axios-Client + WS-Client (Ingress-aware)
│           ├── store/ha.ts          ← Zustand-Store
│           ├── hooks/useWebSocket.ts
│           └── components/{HeaderBar,Dashboard}.tsx
├── .github/workflows/               ← builder.yaml, codeql.yml, lint.yaml
├── .husky/pre-commit                ← Biome + Ruff bei jedem Commit
├── .vscode/                         ← launch.json, tasks.json, extensions.json
├── AGENTS.md                        ← Agenten-Anweisungen (kurz, praktisch)
├── OVERVIEW.md                      ← dieses Dokument
├── QUICKSTART.md                    ← Setup in der zentralen Plattform
├── TEMPLATE_GUIDE.md                ← Ingress/S6/CI im Detail
├── package.json / package-lock.json ← Husky (Root)
├── .python-version                  ← 3.12
├── repository.yaml                  ← Repository-Metadaten für den HA-Store
└── LICENSE                          ← EUPL-1.2
```

---

## 4. Backend im Detail

### 4.1 `example/backend/main.py`

```python
app = FastAPI(title="Home Assistant Add-on", version="1.3.0", lifespan=lifespan)
```

* **Lifespan**: beim Start `ha_client.connect()`, beim Shutdown `ha_client.disconnect()`.
* **`PathNormalizationMiddleware`**: klopft doppelte Slashes aus `scope["path"]`
  (HTTP **und** WebSocket) — der Ingress-Proxy erzeugt sonst `//api/...`.
  Eigene Implementierung, weil `starlette` das nicht mitbringt.
* **Routen**:
  | Route | Zweck |
  |---|---|
  | `GET /api/status` | Status des Add-ons (`Status`-Model) |
  | `GET /api/entities` | Liste der HA-Entities (`HAEntity`-Model) |
  | `POST /api/service/{domain}/{service}` | HA-Service aufrufen |
  | `GET /health` | Healthcheck, auch vom Docker-HEALTHCHECK benutzt |
  | `WS /ws` | WebSocket-Brücke Browser ↔ Backend ↔ HA-Core |
* **`SPAStaticFiles(StaticFiles)`** — die wichtigste Klasse:
  * `index.html` → `Cache-Control: no-cache, no-store, must-revalidate` (+ `Pragma`, `Expires`)
    → nach einem Add-on-Update darf der Browser kein altes HTML cachen, sonst 404 auf
    die neuen Asset-Hashes.
  * Assets (Hash im Dateinamen) → `Cache-Control: public, max-age=31536000, immutable`.
  * `get_response()`: 404 auf Pfade **ohne** Dateiendung → Fallback auf `index.html`
    (Client-Side-Routing überlebt den Reload). Pfade mit Dateiendung sowie
    `api/`- und `ws/`-Pfade werden **nicht** umgeleitet (404 bleibt 404).
  * Der Mount auf `/` kommt **nach** allen API-Routen, sonst fängt er alles ab.

### 4.2 `example/backend/app/router.py`

`APIRouter(prefix="/api", tags=["api"])` mit drei Endpunkten. **Wichtig:** die
Handler sind Platzhalter — sie geben statische Werte zurück:

```python
@router.get("/entities")            # gibt [] zurück  → echte HA-Abfrage fehlt
@router.post("/service/{d}/{s}")    # gibt {"success": True} zurück → kein echter Call
```

Wer das Template produktiv nutzt, implementiert hier den Zugriff auf
`http://supervisor/core/api` (REST) bzw. den Core-WebSocket.

### 4.3 `example/backend/app/ha_client.py`

Asynchroner WebSocket-Client (aiohttp) zu Home Assistant:

* Ziel: `ws://supervisor/core/websocket`
* Token: `SUPERVISOR_TOKEN` aus der Umgebung (vom Supervisor gesetzt)
* Ablauf: `connect()` → `_listen()`-Task → bei `auth_required` wird
  `{"type": "auth", "access_token": …}` gesendet → `auth_ok`/`auth_invalid`
* `handle_message(message)` — vom Browser kommende JSON-Nachrichten:
  * `{"action": "get_entities"}` → `_get_entities()` (**Platzhalter**: liefert `[]`)
  * `{"action": "call_service"}` → `_call_service()` (sendet `call_service` an HA-Core)
  * sonst `{"error": "Unknown action"}`
* `_get_next_message_id()` — monoton steigende Message-IDs für das HA-Protokoll.

### 4.4 `example/backend/app/models.py`

Pydantic-Modelle: `Status` (status, version, message), `HAEntity`
(entity_id, state, attributes), `HAMessage` (type, payload), `ServiceCall`
(domain, service, service_data).

---

## 5. Frontend im Detail

### 5.1 `src/main.tsx`
`ReactDOM.createRoot` → `React.StrictMode` → `ErrorBoundary` → `HashRouter` → `<App/>`.
* **HashRouter** (nicht BrowserRouter): funktioniert ohne Server-Side-Routing auch
  hinter dem Ingress-Prefix.
* **ErrorBoundary**: rendert Runtime-Fehler mit Stack im UI (statt weißer Seite).

### 5.2 `src/App.tsx`
AntD-`ConfigProvider` → `Layout` mit `HeaderBar`, `Content` (Dashboard) und `Footer`.

### 5.3 `src/api/client.ts` — der Ingress-kritische Teil

```ts
export const API_BASE_URL = isProd
  ? window.location.pathname.replace(/\/$/, "") + "/api"
  : "http://localhost:8000/api";

export const WS_URL = isProd
  ? `${protocol}//${window.location.host}${window.location.pathname.replace(/\/$/, "")}/ws`
  : "ws://localhost:8000/ws";
```

* **Kein führendes `/`** und kein hartcodierter Host — der aktuelle Ingress-Pfad
  wird übernommen. Genau das ist der häufigste Fehler bei HA-Add-ons.
* Dev-Modus (`npm run dev`, Port 3000) nutzt absolute localhost-URLs; der
  Vite-Proxy in `vite.config.ts` leitet `/api` und `/ws` auf Port 8000 weiter.
* `HAClient` (Singleton) kapselt Axios (Timeout 10 s) und den WebSocket mit
  **Reconnect-Backoff**: max. 5 Versuche, `min(1000 * 2^attempt, 30000)` ms.

### 5.4 `src/store/ha.ts` — Zustand

`useHAStore` mit `subscribeWithSelector`: `connected`, `status`, `entities[]`,
`error` + Setter (`setConnected`, `setStatus`, `setEntities`, `updateEntity`,
`setError`). `updateEntity` ersetzt ein Entity per `entity_id`.

### 5.5 `src/hooks/useWebSocket.ts`
Verbindet beim Mount, meldet `data.entity`-Nachrichten an den Store
(`updateEntity`), setzt `connected`/`error` und räumt beim Unmount auf.

### 5.6 `src/components/`
* **HeaderBar**: Titel + Badge „Connected/Disconnected“ (aus dem Store).
* **Dashboard**: holt `GET /api/status` (Status-Tag), listet Entities als Cards,
  „Refresh“-Button sendet `{action: "get_entities"}` per WebSocket.

### 5.7 Build-Konfiguration
* `vite.config.ts`: `base: "./"` (**Pflicht** für Ingress), Dev-Proxy `/api` + `/ws`,
  Alias `@` → `./src`, `outDir: "dist"`, keine Sourcemaps.
* `biome.json`: Lint + Format (100 Zeichen, doppelte Quotes, `organizeImports`),
  `noExplicitAny` nur als Warnung. `dist/`, `node_modules/`, `vite.config.ts` ausgenommen.
* `tsconfig.json`: `paths: { "@/*": ["src/*"] }` (matcht den Vite-Alias).

---

## 6. Add-on-Spezifika (das, was HA-Admins betrifft)

### `example/config.yaml`
```yaml
name: Example add-on
version: "1.3.0"
slug: example
arch: [aarch64, amd64]
init: false            # s6-overlay macht den Start
apparmor: false        # Profil liegt trotzdem in apparmor.txt
ingress: true
ingress_port: 8000     # muss zum Uvicorn-Port passen
ingress_entry: /
panel_icon: mdi:application
panel_title: Example Dashboard
homeassistant_api: true
hassio_api: true
hassio_role: admin
map: [share:rw]
options: { log_level: info }
schema: { log_level: "list(debug|info|warning|error)?" }
```
* **Bewusst kein `image:`-Feld** → der Supervisor baut lokal aus dem Dockerfile.
* `log_level` wird über `bashio::config 'log_level'` gelesen und als `LOG_LEVEL` exportiert.

### `example/Dockerfile` (Multi-Stage)
1. **Stage 1** `node:22-alpine`: `npm ci` → `npm run build` → `frontend/dist`.
2. **Stage 2** `$BUILD_FROM` (`ghcr.io/home-assistant/base:3.23`):
   `tempio` (Ingress-Tool) nach `/usr/bin/tempio`, `pip install -r requirements.txt`,
   Backend nach `/app/backend`, `dist/` nach `/app/frontend/dist`, `rootfs/` nach `/`.
3. `HEALTHCHECK` ruft `http://localhost:8000/health`.
4. `LABEL`s: `io.hass.type/name/description` + OCI-Metadaten.

### `example/rootfs` (s6-overlay v3)
* `s6-rc.d/example/type` → `longrun`
* `s6-rc.d/example/run` → `bashio::config 'log_level'`, `cd /app/backend`, `exec python3 main.py`
* `s6-rc.d/example/finish` → schreibt bei Fehlern den Exit-Code nach
  `/run/s6-linux-init-container-results/exitcode` und hält den Container an
  (`/run/s6/basedir/bin/halt`); bei Exit 0 wird der Service neu gestartet.
* `user-bundles.d/user/contents.d/example` → aktiviert den Service (leere Datei).

> **Kein `/etc/services.d/`** — das ist Legacy-S6 und wird nicht mehr verwendet.

### `example/apparmor.txt`
Profilname = Slug (`example`). `apparmor: false` in `config.yaml` heißt nur, dass der
Supervisor es nicht erzwingt — das Profil liegt trotzdem im Image.

---

## 7. Build-, Release- und CI-Prozess

### Lokal bauen (im Add-on-Container)
```bash
bash scripts/ha-stack.sh apps rebuild local_example   # Supervisor baut lokal
bash scripts/ha-stack.sh apps start   local_example
bash scripts/ha-stack.sh logs         local_example
```
(Diese Befehle kommen aus der zentralen Plattform `ha-development`, siehe `QUICKSTART.md`.)

### Release
Genau **zwei** Dateien, ein Commit:
1. `example/config.yaml` → `version:`
2. `example/CHANGELOG.md` → neuer Abschnitt `## X.Y.Z` **oben** (direkt unter der
   Kommentarzeile), Änderungen als Bullet-Liste.

`example/frontend/package.json` hat eine eigene Version und wird für Add-on-Releases
**nicht** angefasst.

### CI (`.github/workflows/`)
* **builder.yaml** — baut für `aarch64` + `amd64`, pusht in **ein** GHCR-Paket
  `ghcr.io/<owner>/addon-example`:
  * pro Architektur Tag `<version>-<arch>`,
  * danach Multi-Arch-Manifest `<version>` und `latest` (per `docker buildx imagetools create`).
  * Grund: ein Cross-Package-Kopieren des Manifests lehnt GHCR mit `403 denied` ab,
    wenn `GITHUB_TOKEN` verwendet wird.
  * `cosign: false` — ohne Cosign-Signatur scheitert sonst die Cache-Verifikation
    bei jedem Lauf („no signatures found“).
  * Die Metadaten aus `config.yaml` werden normalisiert (Quotes entfernt), bevor sie
    als Image-Tag/Label verwendet werden.
* **codeql.yml** — Python + JavaScript/TypeScript, bei Push/PR auf `main` und
  montags 06:00 UTC.
* **lint.yaml** — `frenck/action-addon-linter` (prüft `config.yaml`, `Dockerfile`, `rootfs`).

### Hooks & Qualität
* `.husky/pre-commit`: Biome (nur geänderte `frontend/src`-Dateien) + Ruff
  (nur geänderte `.py`-Dateien, `check --fix` + `format`). Ist Ruff nicht installiert,
  wird es aus `requirements-dev.txt` nachinstalliert; das Cache-Verzeichnis zeigt auf
  `$HOME/.cache/ruff` (das repo-lokale `.ruff_cache` kann root gehören).
* `ruff`: line-length 100, Regeln `E,W,F,I,N,UP,S,B,A,C4`, ignoriert `B008` (FastAPI
  `Depends()`) und `S104` (0.0.0.0 im Container).

---

## 8. Die 10 wichtigsten „Gotchas“ für Agenten

1. **Kein `image:` in `config.yaml`** — sonst zieht der Supervisor statt zu bauen.
2. **`base: "./"` in `vite.config.ts`** — Pflicht, sonst 404 im Ingress-Iframe.
3. **Kein führender `/` in `API_BASE_URL`** und den Ingress-Prefix mitnehmen.
4. **Mount auf `/` kommt zuletzt** — sonst schluckt der StaticFiles-Catch-All die API.
5. **`ingress_port` (8000) = Uvicorn-Port** — sonst ist das Panel leer.
6. **s6 v3-Pfade** `/etc/s6-overlay/s6-rc.d/<service>/` + `type` + User-Bundle.
7. **Der HA-Hostname ist `supervisor`**, nicht `localhost` — für Core-API und WebSocket.
8. **`index.html` nie cachen** — sonst 404 auf neue Asset-Hashes nach einem Update.
9. **Dependency-Bumps in einem Commit** und mit aktualisiertem Lockfile
   (HA-Review-Guidelines).
10. **Python 3.12 / Alpine** — Wheels für andere Plattformen sind nicht nutzbar.

---

## 9. Template kopieren (Checkliste)

1. `example/` → eigenen Verzeichnisnamen umbenennen.
2. `example/config.yaml`: `name`, `slug` (= Verzeichnisname), `version`, `description`, `url`.
3. `example/apparmor.txt`: Profilname = neuer Slug.
4. `example/rootfs/etc/s6-overlay/s6-rc.d/<neuer-slug>/` umbenennen,
   `user-bundles.d/user/contents.d/<neuer-slug>` anlegen, `finish`-Skript anpassen.
5. `.husky/pre-commit`: Pfad-Pattern `^example/frontend/src/` anpassen.
6. `.github/workflows/builder.yaml`: `IMAGE_PATTERN` (`…/addon-<slug>`) anpassen.
7. `example/DOCS.md`, `example/README.md`, `example/CHANGELOG.md` aktualisieren.
8. `repository.yaml`: Name/URL/Maintainer.
9. Abhängigkeiten (`requirements.txt`, `package.json`) anpassen — mit Lockfile!
10. `npm run build` (Frontend), `ruff check .` (Backend), dann Add-on im
    zentralen Stack bauen und testen.

---

## 10. Weiterführende Dokumente

| Datei | Inhalt |
|---|---|
| `AGENTS.md` | kurze, praktische Agenten-Anweisungen (Konventionen, Release-Regeln) |
| `QUICKSTART.md` | Setup in der zentralen Plattform `ha-development` |
| `TEMPLATE_GUIDE.md` | Ingress-Funktionsweise, s6, CI im Detail |
| `example/DOCS.md` | Add-on-Dokumentation für Endnutzer |
| `example/CHANGELOG.md` | Release-Historie |
