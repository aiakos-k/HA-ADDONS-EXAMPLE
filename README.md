# Home Assistant Add-on Repository - Modern Architecture

Ein modernes Blueprint-Repository für **Home Assistant Add-on Entwicklung** mit Best Practices.

![Supports aarch64 Architecture][aarch64-shield]
![Supports amd64 Architecture][amd64-shield]

[![Open your Home Assistant instance and show the add add-on repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Faiakos-k%2FHA-ADDONS-EXAMPLE)

Dieses Repository zeigt die moderne, empfohlene Architektur für HA-Add-ons:
- **Backend**: FastAPI + WebSocket Client zu Home Assistant
- **Frontend**: React + TypeScript + Ant Design
- **Integration**: Ingress UI + Multi-Stage Docker Build

## 📚 Dokumentation

- [OVERVIEW.md](./OVERVIEW.md) — **vollständige Architektur-Beschreibung** (Backend, Frontend, Add-on-Spezifika, Gotchas)
- [AGENTS.md](./AGENTS.md) — kurze Agenten-Anweisungen (Konventionen, Release-Regeln)
- [QUICKSTART.md](./QUICKSTART.md) — Setup in der zentralen Plattform `ha-development`
- [TEMPLATE_GUIDE.md](./TEMPLATE_GUIDE.md) — Ingress-Routing, s6-overlay, CI/CD im Detail
- [Home Assistant Add-on Developer Docs](https://developers.home-assistant.io/docs/add-ons)
- [WebSocket API Reference](https://developers.home-assistant.io/docs/api/websocket/)

## 🔗 Offizielles HA Template

Dieses Repository basiert auf dem offiziellen Home Assistant Apps-Template:
**https://github.com/home-assistant/apps-example**

Bei Updates regelmäßig abgleichen — insbesondere `example/Dockerfile`, `example/config.yaml` und die CI-Workflows.

> **Hinweis:** Das frühere eigene DevContainer (`.devcontainer.json`,
> `devcontainer_bootstrap`) wurde entfernt. Die Entwicklung läuft jetzt in der
> zentralen Plattform `ha-development` (siehe [QUICKSTART.md](./QUICKSTART.md)).

## 🏗️ Add-ons in diesem Repository

### [Example Add-on](./example)

![Supports aarch64 Architecture][aarch64-shield]
![Supports amd64 Architecture][amd64-shield]

Modernes Home Assistant Add-on mit **FastAPI Backend**, **React Frontend** und **WebSocket Integration**.

**Features:**
- ✅ FastAPI REST API + WebSocket
- ✅ React 18 Dashboard
- ✅ TypeScript für Type-Safety
- ✅ Ingress UI Integration
- ✅ Multi-Stage Docker Build
- ✅ s6-overlay v3 (Prozess-Supervision)
- ✅ Zentrale Entwicklungsplattform `ha-development` (kein eigenes DevContainer)
- ✅ Async Architecture
- ✅ Biome (Linting & Formatting, Frontend)
- ✅ Ruff (Linting & Formatting, Backend)
- ✅ Husky Pre-Commit Hooks
- ✅ CodeQL Security Analysis

**Neue Benutzer?** → Siehe [QUICKSTART.md](./QUICKSTART.md)
**Technische Details?** → Siehe [TEMPLATE_GUIDE.md](./TEMPLATE_GUIDE.md)

## 🚀 Schnelleinstieg

### Mit der zentralen Plattform `ha-development`

Dieses Repository hat **kein eigenes DevContainer** mehr. Entwicklung, Home Assistant
(Supervisor + Core) und Toolchain laufen zentral in `ha-development`; das Add-on-Repo
wird unter `projects/ha-addons-example` mit ausgecheckt.

```bash
# 1. Zentrale Plattform holen
git clone <url> ~/ha-development
cd ~/ha-development

# 2. Repos klonen (landet automatisch unter projects/)
bash scripts/bootstrap.sh --clone

# 3. In VS Code öffnen (Multi-Root-Workspace)
code ~/ha-development

# 4. Home Assistant starten
bash scripts/ha-stack.sh up

# 5. Add-on bauen und starten
bash scripts/ha-stack.sh apps rebuild local_example
bash scripts/ha-stack.sh apps start   local_example
```

### Lokale Entwicklung ohne Docker/HA

```bash
# Root-Dependencies installieren (Husky)
npm install

# Backend
cd example/backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Ruff
python main.py

# Frontend (in anderem Terminal)
cd example/frontend
npm ci
npm run dev
```

Backend: http://localhost:8000
Frontend: http://localhost:3000

> **In der zentralen Plattform** öffne die von `ha-stack.sh url` gemeldete Adresse
> → Das Add-on erscheint in der **Seitenleiste**.

## 📁 Projektstruktur

```
ha-addons-example/
├── .github/
│   └── workflows/
│       ├── builder.yaml        # Multi-Arch Docker Build + GHCR Manifest
│       ├── codeql.yml          # CodeQL Security Analysis
│       └── lint.yaml           # HA Add-on Linter
├── .husky/
│   └── pre-commit              # Biome + Ruff vor jedem Commit
├── .vscode/
│   ├── launch.json             # Debug-Konfigurationen (FastAPI / Chrome)
│   ├── extensions.json
│   └── tasks.json              # HA-Stack- und Build-Tasks
├── AGENTS.md                   # Agenten-Anweisungen
├── package.json                # Root (Husky)
├── .python-version             # Python 3.12 (wie im Add-on-Image)
├── example/                    # Example Add-on
│   ├── backend/                # FastAPI Backend
│   │   ├── main.py
│   │   ├── requirements.txt
│   │   ├── requirements-dev.txt  # Ruff
│   │   ├── pyproject.toml      # Ruff-Konfiguration
│   │   └── app/
│   │       ├── router.py
│   │       ├── models.py
│   │       └── ha_client.py
│   ├── frontend/               # React Frontend
│   │   ├── biome.json          # Biome-Konfiguration
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   ├── vite.config.ts
│   │   └── src/
│   │       ├── api/
│   │       ├── store/
│   │       ├── hooks/
│   │       └── components/
│   ├── rootfs/                 # Runtime Files (s6-overlay v3)
│   │   └── etc/s6-overlay/
│   ├── Dockerfile              # Multi-Stage Build
│   ├── config.yaml             # Add-on Config
│   ├── CHANGELOG.md
│   └── DOCS.md
├── LICENSE
└── repository.yaml             # Repository Config
```

## 🔧 Verwendete Technologien

### Backend
- **FastAPI** - Modernes Python Web Framework
- **Python 3.12** - Aktuelle Python Version (wie im Add-on-Image)
- **aiohttp** - Async HTTP Client
- **Pydantic** - Data Validation
- **Uvicorn** - ASGI Server

### Frontend
- **React 18** - UI Framework
- **TypeScript** - Type-safe JavaScript
- **Vite** - Moderne Build Tool
- **Zustand** - State Management
- **Axios** - HTTP Client
- **Biome** - Linting & Formatting

### Backend
- **Ruff** - Python Linting & Formatting

### Infrastructure
- **Docker** - Containerization
- **Alpine Linux** - Leichte Base Image (`ghcr.io/home-assistant/base:3.23`)
- **s6-overlay v3** - Prozess-Supervision im Add-on
- **Home Assistant** - Smart Home Platform
- **GitHub Actions** - CI/CD Pipeline + CodeQL Security Analysis
- **Husky** - Git Pre-Commit Hooks

## 📖 Konfiguration anpassen

### Repository Einstellungen

1. Fork oder klone dieses Repository
2. Passe `repository.yaml` an deine Daten an:

```yaml
name: Mein Add-on Repository
url: https://github.com/username/my-addon-repo
maintainer: Dein Name
```

3. Rename `example/` directory zu deinem Add-on Namen
4. Update `example/config.yaml` — nur `slug:`, `name:` und `version:` anpassen:

```yaml
slug: my_addon              # Wichtig: muss Directory-Namen matchen
name: Mein Custom Add-on
version: "1.0.0"
```

> **Kein `image:` nötig.** Der Supervisor baut lokal aus dem Dockerfile; der CI
> veröffentlicht die Images unter `ghcr.io/<owner>/addon-<slug>` (Multi-Arch-Manifest).

5. Pushe zu deinem Repository
6. Aktiviere GitHub Actions unter Settings → Actions → General

## 🔌 API Integration

### Home Assistant WebSocket

Der HAClient stellt eine persistente Verbindung her:

```python
# backend/app/ha_client.py
client = HAClient()
await client.connect()  # Verbindung zu HA herstellen
```

### Service Calls

```javascript
// Frontend
haClient.callService('light', 'turn_on', {
  entity_id: 'light.living_room'
})
```

### Real-time Updates

WebSocket Updates werden automatisch zum Frontend gestreamt:

```json
{
  "type": "entity_update",
  "entity": {
    "entity_id": "sensor.temp",
    "state": "22.5"
  }
}
```

## 🛠️ Code-Qualität

### Frontend (Biome)

```bash
cd example/frontend
npm run lint        # Prüfen
npm run lint:fix    # Automatisch beheben
npm run format      # Formatieren
```

### Backend (Ruff)

```bash
cd example/backend
ruff check .        # Prüfen
ruff check --fix .  # Automatisch beheben
ruff format .       # Formatieren
```

### Pre-Commit Hooks (Husky)

Nach `npm install` im Repo-Root werden Biome und Ruff automatisch vor jedem Commit ausgeführt. Nur geänderte Dateien werden geprüft.

### Security (CodeQL)

GitHub führt CodeQL automatisch bei jedem Push/PR auf `main` sowie wöchentlich aus. Ergebnisse sind unter **Security → Code scanning** im Repository sichtbar.

---

## 🧪 Testen

### Lokal testen

```bash
# Build Docker Image
docker build -t test_addon ./example

# Run in Docker
docker run --network="host" test_addon
```

### Im Home Assistant (zentrale Plattform)

```bash
cd ~/ha-development

# Rebuild & Start Add-on
bash scripts/ha-stack.sh apps rebuild local_example
bash scripts/ha-stack.sh apps start   local_example

# View Logs
bash scripts/ha-stack.sh logs local_example
```

## 📝 Weitere Schritte nach Setup

- [ ] Repository forken/klonen
- [ ] `npm install` im Repo-Root ausführen (Husky aktivieren)
- [ ] `repository.yaml` anpassen
- [ ] `example` directory umbenennen
- [ ] `config.yaml` aktualisieren
- [ ] GitHub Actions konfigurieren
- [ ] GitHub Container Registry Setup
- [ ] Dein First Add-on publishen!

## 🐛 Häufige Probleme

### Add-on startet nicht
```bash
docker logs addon_local_example
```

### Frontend wird nicht angezeigt / 404 Not Found
```bash
# Frontend muss mit relativen Pfaden gebaut werden (base: './' in vite.config.ts)
cd example/frontend
npm run build
```
→ Siehe [TEMPLATE_GUIDE.md](./TEMPLATE_GUIDE.md) für Details zum Ingress-Routing

### Add-on nicht in der Seitenleiste
```bash
# Add-on neu bauen und starten
ha apps rebuild --force local_example
ha apps start local_example
```

### WebSocket Verbindung fehlgeschlagen
- Im Add-on läuft der WebSocket über den Hostnamen `supervisor`
- Nicht `localhost`!

## Support

If you find this project useful, consider buying me a coffee or donating via PayPal:

<a href="https://www.buymeacoffee.com/aiakosmk" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-blue.png" alt="Buy Me a Coffee" height="50"></a>

<a href="https://paypal.me/MKPp1107" target="_blank"><img src="https://raw.githubusercontent.com/stefan-niedermann/paypal-donate-button/master/paypal-donate-button.png" alt="Donate via PayPal" height="70"></a>

## 📄 Lizenz

European Union Public Licence v. 1.2 (EUPL-1.2) — siehe [LICENSE](./LICENSE)

EUPL-1.2 ist kompatibel mit GPL v2/v3, AGPL v3, LGPL v2.1/v3, MPL v2 und anderen (siehe Anhang der Lizenz).

---

**Viel Spaß bei der Add-on Entwicklung! 🏠✨**

[aarch64-shield]: https://img.shields.io/badge/aarch64-yes-green.svg
[amd64-shield]: https://img.shields.io/badge/amd64-yes-green.svg
[armv7-shield]: https://img.shields.io/badge/armv7-yes-green.svg
