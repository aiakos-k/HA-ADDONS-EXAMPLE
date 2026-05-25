# Quickstart Guide — Home Assistant Add-on Template

## Prerequisites

- VS Code with **Dev Containers** extension
- Docker Desktop
- Git

---

## Setup (DevContainer)

```bash
# 1. Clone the repository
git clone https://github.com/aiakos-k/HA-ADDONS-EXAMPLE.git
cd ha-addons-example

# 2. Install root dependencies (activates Husky pre-commit hooks)
npm install

# 3. Open in VS Code
code .
```

Then: **Command Palette** (`Ctrl+Shift+P`) → `Dev Containers: Reopen in Container`

The container builds automatically and `devcontainer_bootstrap` runs on first start:
- Installs backend + frontend dependencies
- Starts Home Assistant Supervisor

---

## Start Home Assistant

After the container is ready, start the Supervisor if it is not already running:

```bash
supervisor_run
```

Home Assistant is available at **http://localhost:7123**

---

## Install the Add-on

1. Go to **Settings → Add-ons → Add-on Store** in Home Assistant
2. Find **Example add-on** under Local add-ons
3. Click **Install**

The Supervisor builds the image locally from the Dockerfile (no registry needed).
The add-on appears in the sidebar as **Example Dashboard** via Ingress.

---

## Useful Commands

```bash
# Rebuild and restart the add-on after code changes
ha apps rebuild --force local_example
ha apps start local_example

# View add-on logs
ha apps logs -f local_example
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
| `.devcontainer.json` | VS Code DevContainer config |
| `.github/workflows/codeql.yml` | CodeQL security analysis |
| `.husky/pre-commit` | Pre-commit hook (Biome + Ruff) |
| `package.json` | Root package (Husky) |
| `devcontainer_bootstrap` | Post-start setup + Supervisor monitor |

---

## Troubleshooting

### Add-on install fails with `403` / image pull error

The `image:` field is intentionally absent from `config.yaml` — local dev always
builds from the Dockerfile. If an `image:` line somehow ended up in `config.yaml`,
remove it.

### Add-on panel missing from sidebar

```bash
ha apps rebuild --force local_example
ha apps start local_example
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
3. Update `build.yaml` labels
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
- [TEMPLATE_GUIDE.md](./TEMPLATE_GUIDE.md) — Ingress routing, DevContainer patches, CI/CD details
