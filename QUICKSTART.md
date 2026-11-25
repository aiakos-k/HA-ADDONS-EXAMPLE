# Quickstart Guide — Home Assistant Add-on Template

## Prerequisites

- Docker (als Host-Runtime)
- Git
- VS Code (optional — die Toolchain steckt im zentralen DevContainer)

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

Der zentrale DevContainer bringt mit: Python/uv, Node 20 (+ Node 22 für
KI-Agenten), Ruff, Biome, ESPHome, PlatformIO, Pi, Claude Code und Copilot CLI.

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

---

## Important Files

| File | Purpose |
|---|---|
| `example/config.yaml` | Add-on manifest (name, slug, ports, options) |
| `example/Dockerfile` | Multi-stage build (React + FastAPI) |
| `example/backend/app/main.py` | FastAPI application entry point |
| `example/backend/app/ha_client.py` | Home Assistant WebSocket client |
| `example/backend/pyproject.toml` | Ruff configuration |
| `example/backend/requirements-dev.txt` | Dev dependencies (Ruff) |
| `example/frontend/src/App.tsx` | React app root |
| `example/frontend/src/api/client.ts` | Frontend API client (Ingress-aware) |
| `example/frontend/biome.json` | Biome linter/formatter configuration |
| `.github/workflows/codeql.yml` | CodeQL security analysis |
| `.husky/pre-commit` | Pre-commit hook (Biome + Ruff) |
| `package.json` | Root package (Husky) |

> Supervisor, Home Assistant Core, DevContainer und Toolchain liegen in der
> zentralen Plattform `ha-development` (Verzeichnis `projects/ha-addons-example`).

---

## Troubleshooting

### Supervisor-Patches fehlen (z. B. `docker_gateway_unprotected`)

```bash
cd ~/ha-development
bash scripts/ha-stack.sh patch    # Patches anwenden und Supervisor neu starten
```

### Add-on install fails with `403` / image pull error

The `image:` field is intentionally absent from `config.yaml` — local dev always
builds from the Dockerfile. If an `image:` line somehow ended up in `config.yaml`,
remove it.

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

## Code Quality

```bash
# Frontend — lint and format
cd example/frontend
npm run lint:fix   # Biome: fix all auto-fixable issues
npm run format     # Biome: format all files

# Backend — lint and format
cd example/backend
ruff check --fix . # fix all auto-fixable issues
ruff format .      # format all files
```

Husky runs both tools automatically on every `git commit` — only staged files are checked.

---

## Creating a New Add-on from This Template

1. Rename the `example/` folder to your add-on name
2. Update `slug:`, `name:`, `version:` in `config.yaml`
3. Update the `IMAGE_PATTERN` in `.github/workflows/builder.yaml`
4. Update the grep pattern in `.husky/pre-commit` if the directory name changed
5. Implement your backend + frontend
6. Push to GitHub → CI automatically builds and pushes
   `ghcr.io/<owner>/<slug>-{arch}` to GHCR (no extra config needed)

---

## Resources

- [Home Assistant Add-on Docs](https://developers.home-assistant.io/docs/add-ons/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/tutorial/)
- [React Documentation](https://react.dev/learn)
- [HA WebSocket API](https://developers.home-assistant.io/docs/api/websocket/)
- [TEMPLATE_GUIDE.md](./TEMPLATE_GUIDE.md) — Ingress-Routing, CI/CD-Details
