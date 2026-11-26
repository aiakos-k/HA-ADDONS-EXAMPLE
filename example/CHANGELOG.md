<!-- https://developers.home-assistant.io/docs/add-ons/presentation#keeping-a-changelog -->

## 1.3.0

- Move the service definition to S6 overlay v3 (`rootfs/etc/s6-overlay/s6-rc.d/example/`) and drop the legacy `rootfs/etc/services.d/` layout
- Remove the repository-local DevContainer (`.devcontainer.json`, `.devcontainer-lock.json`, `devcontainer_bootstrap`) — development now happens in the central `ha-development` platform
- Build the frontend with Node 22 in the Dockerfile
- Define the base image via `ARG BUILD_FROM` in the Dockerfile (no `build.yaml`) and add the `io.hass.*` image labels
- Rework the builder workflow: one GHCR package (`ghcr.io/<owner>/addon-example`) with per-architecture tags (`<version>-<arch>`) plus a multi-arch manifest (`<version>`, `latest`), normalized add-on metadata and `cosign: false`
- Update the CodeQL and lint workflows (`actions/checkout@v7`)
- Pre-commit hook: install Ruff on demand and use a user-writable Ruff cache directory
- Add `AGENTS.md`, `.python-version` (Python 3.12), `.vscode/launch.json` and `.vscode/extensions.json`
- Ruff target version `py312` and documented lint rule selection
- Fix the cache headers of the single-page application: `index.html` is served with `no-cache, no-store, must-revalidate`, the hashed asset files with `public, max-age=31536000, immutable`, and unknown paths without a file extension fall back to `index.html` (client-side routing survives a page reload)
- Update backend dependencies:
	- `fastapi` to `0.136.3`
	- `uvicorn` to `0.48.0`
	- `pydantic` to `2.13.4`
	- `pydantic-settings` to `2.14.1`
	- `ruff` dev requirement to `>=0.15.14`
- Update frontend dependencies:
	- `react` and `react-dom` to `19.2.7`
	- `@types/react` to `19.2.16`
	- `@ant-design/icons` to `6.2.5`
	- `axios` to `1.17.0`
	- `zustand` to `5.0.14`

## 1.2.1

- Improve the DevContainer bootstrap and Supervisor patch flow for current Home Assistant/Supervisor builds
- Update the local Home Assistant access path to `http://localhost:8123`
- Update backend dependencies:
	- `fastapi` to `0.136.0`
	- `uvicorn` to `0.45.0`
	- `python-dotenv` to `1.2.2`
	- `aiohttp` to `3.13.5`
	- `pydantic` to `2.13.3`
	- `pydantic-settings` to `2.14.0`
	- `python-json-logger` to `4.1.0`
	- `ruff` dev requirement to `>=0.15.11`
- Update frontend dependencies:
	- `axios` to `1.15.2`
	- `react-router-dom` to `7.14.2`
	- `@ant-design/icons` to `6.2.3`
	- `antd` to `6.4.3`
	- `vite` to `8.0.10`
- Update CI dependency `tj-actions/changed-files` to `v47`

## 1.2.0

- Add an apparmor profile
- Update to 3.15 base image with s6 v3
- Add a sample script to run as service and constrain in aa profile

## 1.1.0

- Updates

## 1.0.0

- Initial release
