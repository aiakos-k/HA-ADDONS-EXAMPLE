<!-- https://developers.home-assistant.io/docs/add-ons/presentation#keeping-a-changelog -->

## 1.3.0

- Migrate the service definitions from the legacy `/etc/services.d` layout to
  S6 overlay v3 (`/etc/s6-overlay/s6-rc.d`) with a user bundle
- Use the current `finish` script logic for S6 overlay v3
- Define the base image via `ARG BUILD_FROM` in the Dockerfile (no `build.yaml`)
- Add the `io.hass.*` image labels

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
