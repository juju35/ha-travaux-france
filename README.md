# ha-travaux-france

<!-- ha-marketplace:exclude-start -->
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![HACS Validation](https://github.com/juju35/ha-travaux-france/actions/workflows/hacs.yml/badge.svg)](https://github.com/juju35/ha-travaux-france/actions/workflows/hacs.yml)
[![Validate](https://github.com/juju35/ha-travaux-france/actions/workflows/validate.yml/badge.svg)](https://github.com/juju35/ha-travaux-france/actions/workflows/validate.yml)
[![Lint](https://github.com/juju35/ha-travaux-france/actions/workflows/lint.yml/badge.svg)](https://github.com/juju35/ha-travaux-france/actions/workflows/lint.yml)
[![Release](https://img.shields.io/github/v/release/juju35/ha-travaux-france)](https://github.com/juju35/ha-travaux-france/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/juju35/ha-travaux-france/blob/main/LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/julienstep9)
<!-- ha-marketplace:exclude-end -->

<p align="center"><img src="https://raw.githubusercontent.com/juju35/ha-travaux-france/main/custom_components/travaux_france/brand/icon.png" alt="Roadworks France" width="120"></p>

<p align="center">💛 <b>Free and open source.</b> Support my work with a coffee or a <a href="https://github.com/juju35/ha-travaux-france">star on GitHub ⭐</a><br>
<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="36"></a></p>

Roadworks and closures around a point on the national roads of France, from the open data of Bison Futé.

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-travaux-france&category=integration)

## Features

- **What is under way now**: the works to come and those that are over are left out
- **Closures apart** from the other works
- **The nearest event**, with its road and its description
- **Several areas**: one device per area
- Update every 30 minutes
- 22 languages, diagnostics without personal data

## Prerequisites

- Home Assistant 2025.8.0 or newer
- Outbound access to `tipi.bison-fute.gouv.fr` (Bison Futé)
- A point in France. Only the national roads that the State runs are covered: no motorway under concession, no departmental road, no street

<!-- ha-marketplace:exclude-start -->
## Installation

### Via the Marketplace (recommended)

Click the button below to add the repository directly:

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-travaux-france&category=integration)

Then click **Install** and restart Home Assistant.

Or manually:

1. Go to **Settings → Marketplace → Add from link**
2. Paste `https://github.com/juju35/ha-travaux-france`
3. Select **Integration** and click **Add**
4. Click **Install** and restart Home Assistant

### Manual

1. Download `travaux_france.zip` from the [latest release](https://github.com/juju35/ha-travaux-france/releases/latest)
2. Extract it into `/config/custom_components/travaux_france/`
3. Restart Home Assistant
<!-- ha-marketplace:exclude-end -->

## Configuration

Go to **Settings → Devices & services → Add integration** and search for **Roadworks France**.

Give the area a name, place the point on the map and set the radius (up to 100 km, 20 km by default). The point starts on the home set in Home Assistant. Add the integration again to watch another area.

### Sensors

| Sensor | Description |
|---|---|
| Active roadworks | Number of works under way |
| Closed roads | Number of closures |
| Nearest event distance | Distance |
| Nearest event | Road and description, in French as published |

## How it works

The whole national file (DATEX II) is downloaded and sorted in Home Assistant, once for all your areas.

Nothing about you is sent: the file is the same for everybody, and the diagnostics do not hold your point.

To debug:

```yaml
logger:
  default: warning
  logs:
    custom_components.travaux_france: debug
```

## Development

```bash
pip install -r requirements_test.txt
uvx ruff check .
uvx ruff format --check .
pytest
```

The CI runs the tests on the latest Home Assistant and on 2025.8.0, the oldest supported.

### Releasing

1. Bump `version` in `custom_components/travaux_france/manifest.json` and `VERSION` in `custom_components/travaux_france/const.py`
2. Add a `## <version> - <date>` section at the top of [CHANGELOG.md](https://github.com/juju35/ha-travaux-france/blob/main/CHANGELOG.md)
3. Merge to `main`, then run the **Release** workflow by hand (`gh workflow run release.yml`)

## Translations

The integration follows the language of Home Assistant. Currently supported:

| Language | Code |
|---|---|
| Français | `fr` |
| English | `en` |
| Deutsch | `de` |
| Español | `es` |
| Српски (Serbian, Cyrillic) | `sr` |
| Srpski (Serbian, Latin) | `sr-Latn` |
| Italiano | `it` |
| Nederlands | `nl` |
| Português (Portugal) | `pt` |
| Polski | `pl` |
| Română | `ro` |
| Dansk | `da` |
| Svenska | `sv` |
| Български | `bg` |
| Русский | `ru` |
| Українська | `uk` |
| Magyar | `hu` |
| Slovenčina | `sk` |
| Čeština | `cs` |
| Slovenščina | `sl` |
| Latviešu | `lv` |
| Ελληνικά | `el` |

Contributions for additional languages are welcome!

## License

[MIT](https://github.com/juju35/ha-travaux-france/blob/main/LICENSE)

## Support

If you find this project useful, you can support its development:

<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50"></a>
