# Template Guide: FastAPI + React Add-on für Home Assistant

Dieses Dokument beschreibt alle Entscheidungen und Konfigurationen, die notwendig waren,
damit dieses Template (FastAPI Backend + Vite/React Frontend) als Home Assistant Add-on
korrekt über Ingress funktioniert.

---

## 1. Wie Home Assistant Ingress funktioniert

Home Assistant betreibt einen Reverse-Proxy (im Supervisor). Wenn ein Add-on `ingress: true`
hat, wird es unter folgendem Pfad erreichbar:

```
/api/hassio_ingress/<session_token>/
```

Der Token ist dynamisch und ändert sich bei jedem Add-on-Restart. Der Supervisor leitet
Requests an den `ingress_port` des Add-on-Containers weiter und **entfernt dabei den
Ingress-Prefix** — das Add-on sieht also nur `/`, `/api/...`, `/assets/...` etc.

**Kernproblem**: Das Frontend wird in einem `<iframe>` geladen. Die URL in der Adressleiste
ist `http://ha:8123/api/hassio_ingress/<token>/`. Wenn das Frontend absolute Pfade
verwendet (`/assets/...`), sucht der Browser unter `http://ha:8123/assets/...` —
das gibt 404, weil der Ingress-Prefix fehlt.

---

## 2. Die Lösung: Relative Pfade

### 2.1 Vite Config (`frontend/vite.config.ts`)

```ts
export default defineConfig({
  base: './',   // ← Entscheidend! Erzeugt relative Asset-Pfade
  // ...
})
```

**Ohne `base: './'`** generiert Vite:
```html
<script src="/assets/index-abc123.js"></script>
```
→ Browser lädt `http://ha:8123/assets/index-abc123.js` → **404**

**Mit `base: './'`** generiert Vite:
```html
<script src="./assets/index-abc123.js"></script>
```
→ Browser löst relativ zur aktuellen URL auf → `http://ha:8123/api/hassio_ingress/<token>/assets/index-abc123.js` → **funktioniert**

### 2.2 API Client (`frontend/src/api/client.ts`)

```ts
// Produktion: relative Pfade (kein führender /)
export const API_BASE_URL = isProd ? "api" : "http://localhost:8000/api";

// WebSocket: basierend auf aktuellem Pfad
export const WS_URL = isProd
  ? `wss://${window.location.host}${window.location.pathname.replace(/\/$/, '')}/ws`
  : "ws://localhost:8000/ws";
```

- `"api"` statt `"/api"` — damit der Request relativ zum Ingress-Pfad geht
- `window.location.pathname` enthält den Ingress-Prefix, der für WebSocket benötigt wird

---

## 3. Backend-Konfiguration (`backend/main.py`)

```python
# API-Routen werden ZUERST registriert
app.include_router(router)  # /api/...

@app.get("/health")
async def health_check(): ...

@app.websocket("/ws")
async def websocket_endpoint(websocket): ...

# Static Files werden ZULETZT gemountet (Catch-All)
app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")
```

**Wichtig:**
- `StaticFiles` mit `html=True` liefert `index.html` für alle unbekannten Routen aus
  (SPA-Fallback)
- Der Mount auf `/` muss **nach** allen API-Routen kommen, sonst fängt er alles ab
- **Kein separater `/dashboard`-Pfad** nötig — das Frontend wird direkt am Root serviert

---

## 4. Add-on Config (`config.yaml`)

```yaml
ingress: true
ingress_port: 8000          # Port auf dem uvicorn lauscht
ingress_entry: /               # Root-Pfad, nicht /dashboard
panel_icon: mdi:application
panel_title: Example Dashboard
```

- `ingress_port` muss mit dem uvicorn-Port übereinstimmen (8000)
- `ingress_entry: /` — der Supervisor lädt diese URL beim Öffnen des Panels
- `init: false` — wir verwenden s6-overlay für den Prozess-Start

---

## 5. Dockerfile (Multi-Stage Build)

```dockerfile
# Stage 1: Frontend bauen
ARG BUILD_FROM=ghcr.io/home-assistant/base:3.23

FROM node:22-alpine AS frontend-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci --omit=dev
COPY frontend/ ./
RUN npm run build              # erzeugt dist/ mit relativen Pfaden

# Stage 2: Finales Image
FROM $BUILD_FROM
# Python + Dependencies installieren
COPY backend/ /app/backend/
COPY --from=frontend-build /app/frontend/dist /app/frontend/dist
```

- Frontend wird im Build-Stage kompiliert, nur `dist/` wird ins finale Image kopiert
- `BUILD_FROM` hat einen Standardwert direkt im Dockerfile (kein `build.yaml` mehr nötig)
- Der Supervisor übergibt `BUILD_FROM` beim Build, falls er es ermitteln kann; sonst greift der Default
- `TARGETARCH` (Docker BuildKit) bestimmt die Zielarchitektur für Binaries wie `tempio`

---

## 6. Service-Start (`rootfs/etc/s6-overlay/s6-rc.d/example/run`)

```bash
#!/command/with-contenv bashio
cd /app/backend
exec python3 main.py
```

- Das Add-on läuft unter **s6-overlay v3** (`/etc/s6-overlay/s6-rc.d/<service>/`), nicht
  mehr unter dem Legacy-Layout `/etc/services.d/`
- `type` (Datei mit Inhalt `longrun`) definiert den Service-Typ,
  `user-bundles.d/user/contents.d/example` aktiviert den Service im User-Bundle
- `bashio` stellt Umgebungsvariablen bereit (`SUPERVISOR_TOKEN`, etc.)
- `exec` ersetzt den Shell-Prozess → s6-overlay kann den Prozess überwachen
- `finish` beendet bei einem Fehler den Container und schreibt den Exit-Code

---

## 7. Entwicklungsumgebung (zentrale Plattform `ha-development`)

Dieses Repository hat **kein eigenes DevContainer** mehr. Supervisor, Home Assistant
Core, Toolchain und DevContainer liegen zentral in `ha-development`; die Add-on-Repos
werden unter `projects/<repo>` ausgecheckt und im Multi-Root-Workspace geöffnet.

> Referenz: [home-assistant/apps-example](https://github.com/home-assistant/apps-example)
> — regelmäßig abgleichen, insbesondere `.vscode/tasks.json`.

**Zentrale Werkzeuge:**

- Python **3.12** (identisch zum Add-on-Image) via `uv`
- Node **22** für den Frontend-Build
- Ruff (Backend) und Biome (Frontend)
- Home Assistant Supervisor + Core für den lokalen Add-on-Test

| Thema | Ort |
|---|---|
| DevContainer (Toolchain, KI-Agenten) | `ha-development/.devcontainer/` |
| Supervisor + Core | `ha-development/scripts/ha-stack.sh` |
| Supervisor-Patches (Dev-Host) | `ha-development/scripts/ha-stack.sh` → `apply_supervisor_patches()` |
| Lint / Tests | `ha-development/scripts/lint-addons.sh`, `test-addons.sh` |

**Patches:** Die Systemprüfungen des Supervisors (systemd, os-agent, Journal,
Docker-Logging) sind auf einem normalen Linux-Host nicht erfüllbar. Die zentrale
Plattform patcht den Supervisor deshalb automatisch:

```bash
cd ~/ha-development
bash scripts/ha-stack.sh patch    # Patches anwenden, Supervisor neu starten
```

**Wichtig:** Kein `.devcontainer.json` in diesem Repo — VS Code würde sonst einen
zweiten Container starten und mit dem zentralen Container um Ports kollidieren.

---

## 8. Ingress Panel aktivieren

Damit das Add-on in der HA-Seitenleiste erscheint, muss `ingress_panel: true` gesetzt werden:

```bash
curl -X POST \
  -H "Authorization: Bearer $SUPERVISOR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"ingress_panel": true}' \
  http://supervisor/addons/local_example/options
```

---

## 9. Zusammenfassung: Was muss stimmen

| Komponente | Einstellung | Warum |
|---|---|---|
| `vite.config.ts` | `base: './'` | Relative Asset-Pfade für Ingress-iframe |
| `client.ts` | `API_BASE_URL = "api"` (ohne `/`) | Relative API-Requests |
| `client.ts` | `window.location.pathname` für WS | WebSocket braucht vollen Ingress-Pfad |
| `main.py` | `app.mount("/", StaticFiles(...))` | Frontend am Root servieren |
| `main.py` | Static mount **nach** API-Routen | Sonst fängt Catch-All die API ab |
| `config.yaml` | `ingress_port: 8000` | Muss zum uvicorn-Port passen |
| `config.yaml` | `ingress_entry: /` | Supervisor lädt Root-URL |
| `config.yaml` | kein `image:`-Feld | Supervisor baut lokal aus dem Dockerfile; CI nutzt `IMAGE_PATTERN` |
| `Dockerfile` | `ARG BUILD_FROM=ghcr.io/home-assistant/base:3.23` | Default Base Image ohne build.yaml |
| `Dockerfile` | Multi-Stage: `npm run build` | Frontend wird mit `base: './'` gebaut |
| `rootfs/etc/s6-overlay/s6-rc.d/example/` | s6-overlay v3 Service | Kein Legacy `/etc/services.d` |

---

## 10. Code-Qualität & CI

### 10.1 Biome (Frontend)

Biome ersetzt ESLint + Prettier in einem einzigen Tool ohne externe Plugin-Abhängigkeiten.
Konfiguration: `example/frontend/biome.json`

```bash
cd example/frontend
npm run lint        # Prüfen (kein Schreiben)
npm run lint:fix    # Probleme automatisch beheben
npm run format      # Alle Dateien formatieren
```

### 10.2 Ruff (Backend)

Ruff ist ein schneller Python-Linter und -Formatter (ersetzt flake8 + isort + black).
Konfiguration: `example/backend/pyproject.toml`

```bash
cd example/backend
pip install -r requirements-dev.txt   # einmalig

ruff check .         # Prüfen
ruff check --fix .   # Automatisch beheben
ruff format .        # Formatieren
```

### 10.3 Husky Pre-Commit Hook

`.husky/pre-commit` läuft automatisch bei jedem `git commit`:
- Erkennt geänderte `.ts/.tsx/.js/.jsx`-Dateien unter `example/frontend/src/` → führt Biome aus
- Erkennt geänderte `.py`-Dateien → führt Ruff check + format aus
- Staged Dateien werden nach dem Fix automatisch neu hinzugefügt
- Ist Ruff nicht installiert, wird es aus `example/backend/requirements-dev.txt` nachinstalliert
- Ruff nutzt ein benutzerschreibbares Cache-Verzeichnis (`$HOME/.cache/ruff`)

**Wichtig beim Umbenennen des Add-ons:** Die Grep-Patterns im Hook an den neuen Verzeichnisnamen anpassen.

### 10.4 CodeQL (GitHub Actions)

`.github/workflows/codeql.yml` analysiert Python und JavaScript/TypeScript:
- Bei jedem Push/PR auf `main`
- Wöchentlich (montags 06:00 UTC)
- Ergebnisse unter **Security → Code scanning alerts** im Repository

### 10.5 CI-Build (GitHub Actions)

`.github/workflows/builder.yaml` baut und veröffentlicht das Add-on-Image:
- Alle Architekturen landen in **einem** GHCR-Paket (`ghcr.io/<owner>/addon-example`)
- Pro Architektur: Tag `<version>-<arch>`, danach ein Multi-Arch-Manifest `<version>` + `latest`
- `cosign: false` — ohne Cosign-Signatur würde die Cache-Verifikation bei jedem Lauf fehlschlagen

---

## 11. Häufige Fehler (Ingress & Betrieb)

**404 Not Found im Dashboard:**
→ Prüfe `base: './'` in `vite.config.ts` und rebuild das Frontend

**Add-on nicht in Seitenleiste:**
→ `ingress_panel: true` über Supervisor-API setzen (siehe Abschnitt 8)

**Assets laden nicht (net::ERR_ABORTED 404):**
→ `base` in vite.config.ts ist nicht `'./'`, oder Frontend wurde nicht neu gebaut

**API-Requests gehen an falschen Host:**
→ `API_BASE_URL` darf in Produktion keinen führenden `/` haben → `"api"` statt `"/api"`
