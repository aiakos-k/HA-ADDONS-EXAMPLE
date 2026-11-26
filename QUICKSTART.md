# Quickstart Guide — Home Assistant Add-on Template

## Prerequisites

- Docker (als Host-Runtime)
- Git
- VS Code (optional — die Toolchain steckt im zentralen DevContainer)
- Für die lokale Entwicklung ohne Container: **Python 3.12** und **Node.js 22**

---

## Setup (zentrale Plattform `ha-development`)

Dieses Repository wird **innerhalb** der zentralen Plattform `ha-development`
entwickelt. Es gibt **kein eigenes DevContainer** in diesem Repo mehr: VS Code
würde sonst für den Ordner einen zweiten Container starten und mit dem zentralen
Container um Ports kollidieren.

```bash
# 1. Zentrale Plattform holen
git clone <url> ~/ha-development
cd ~/ha-development

# 2. Add-on-Repository klonen (landet automatisch unter projects/)
bash scripts/bootstrap.sh --clone

# 3. Root-Abhängigkeiten installieren (aktiviert Husky pre-commit)
cd projects/ha-addons-example && npm install

# 4. In VS Code öffnen
code ~/ha-development
```

Der zentrale DevContainer bringt mit: Python/uv (3.12), Node 22, Ruff, Biome,
ESPHome, PlatformIO, Pi, Claude Code und Copilot CLI.

---

## Start Home Assistant

Supervisor und Home Assistant Core laufen zentral (Variante B, Supervisor gegen
den Docker-Daemon des Hosts):

```bash
cd ~/ha-development
bash scripts/ha-stack.sh up      # Supervisor + Core starten
bash scripts/ha-stack.sh url     # URL der HA-Oberfläche
```

Home Assistant ist danach unter der von `ha-stack.sh url` gemeldeten Adresse
erreichbar (Standard: **http://localhost**).

---

## Supervisor-Patches

Die Systemprüfungen des Supervisors (systemd, os-agent, Journal, Docker-Logging)
sind auf einem normalen Linux-Host nicht erfüllbar. Die zentrale Plattform
patcht den Supervisor deshalb automatisch und startet ihn neu:

```bash
cd ~/ha-development
bash scripts/ha-stack.sh patch    # Patches anwenden, Supervisor neu starten
```

Die Patches sind idempotent und werden bei jedem `ha-stack.sh up` erneut
angewendet und verifiziert.

---

## Install the Add-on

```bash
bash scripts/ha-stack.sh apps install local_example
bash scripts/ha-stack.sh apps start   local_example
```

Der Supervisor baut das Image lokal aus dem Dockerfile (kein Registry nötig).
Das Add-on erscheint in der Seitenleiste als **Example Dashboard** (Ingress).

---

## Useful Commands

```bash
# Alles zentral (Prefix: bash scripts/ha-stack.sh)
bash scripts/ha-stack.sh apps rebuild local_example   # neu bauen
bash scripts/ha-stack.sh apps start   local_example   # starten
bash scripts/ha-stack.sh logs         local_example   # Logs
bash scripts/ha-stack.sh status                       # Übersicht
```

Die gleichen Befehle gibt es als **VS Code Tasks** (`.vscode/tasks.json`).

---

## Lokal ohne Container

```bash
# Backend (Terminal 1)
cd example/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py

# Frontend (Terminal 2)
cd example/frontend
npm ci          # Lockfile ist eingecheckt — wie im Dockerfile
npm run dev
```

Frontend: http://localhost:3000
Backend: http://localhost:8000/docs

Für einen Produktions-Build: `npm run build` — das Ergebnis landet in
`frontend/dist/` und wird vom Backend ausgeliefert.

---

## Release

Ein Release ist ein reiner Versions-Bump, keine Logikänderung. Commit-Message:
`Release <X.Y.Z>`.

1. `example/CHANGELOG.md` — neuen Abschnitt `## <X.Y.Z>` ganz oben
   (direkt unter der Kommentarzeile) mit den Änderungen als Bullet-Liste
2. `example/config.yaml` — Feld `version: "<X.Y.Z>"`

Weitere Infos zu Abhängigkeits-Updates: `example/backend/requirements.txt`
(Pins mit `==`) und `example/frontend/package.json` + `package-lock.json`.
Nach npm-/pip-Updates immer `npm ci` bzw. Build erneut ausführen, da Major-Sprünge
(etwa TypeScript 7) Konfigurationsänderungen erfordern können.

---

## Important Files

| File | Purpose |
|---|---|
| `example/config.yaml` | Add-on manifest (name, slug, options) |
| `example/Dockerfile` | Multi-stage build (React + FastAPI) |
| `example/backend/main.py` | FastAPI application entry point |
| `example/backend/app/ha_client.py` | Home Assistant WebSocket client |
| `example/frontend/src/App.tsx` | React app root |
| `example/frontend/src/api/client.ts` | Frontend API client (Ingress-aware) |
| `.github/workflows/builder.yaml` | CI: build & publish the add-on image |
| `.github/workflows/codeql.yml` | CodeQL security analysis |
| `.husky/pre-commit` | Pre-commit hook (Biome + Ruff) |
| `package.json` | Root package (Husky) |

> Supervisor, Home Assistant Core, DevContainer und Toolchain liegen in der
> zentralen Plattform `ha-development` (Verzeichnis `projects/ha-addons-example`).

---

## Troubleshooting

### Add-on install fails with `docker_gateway_unprotected`

```bash
cd ~/ha-development
bash scripts/ha-stack.sh patch    # Patches anwenden, Supervisor neu starten
```

### Onboarding: "Failed to save: Unknown error"

Same cause — `bash scripts/ha-stack.sh patch` ausführen.

### Add-on panel missing from sidebar

```bash
cd ~/ha-development
bash scripts/ha-stack.sh apps rebuild local_example
bash scripts/ha-stack.sh apps start   local_example
```

### Port already in use

```bash
lsof -i :8000   # find process
kill -9 <PID>
```

---

## Resources

- [Home Assistant Add-on Docs](https://developers.home-assistant.io/docs/add-ons/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/tutorial/)
- [React Documentation](https://react.dev/learn)
- [HA WebSocket API](https://developers.home-assistant.io/docs/api/websocket/)
- [TEMPLATE_GUIDE.md](./TEMPLATE_GUIDE.md) — Ingress routing, s6-overlay, CI/CD details
