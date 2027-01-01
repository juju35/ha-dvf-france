# ha-dvf-france

<!-- ha-marketplace:exclude-start -->
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![HACS Validation](https://github.com/juju35/ha-dvf-france/actions/workflows/hacs.yml/badge.svg)](https://github.com/juju35/ha-dvf-france/actions/workflows/hacs.yml)
[![Validate](https://github.com/juju35/ha-dvf-france/actions/workflows/validate.yml/badge.svg)](https://github.com/juju35/ha-dvf-france/actions/workflows/validate.yml)
[![Lint](https://github.com/juju35/ha-dvf-france/actions/workflows/lint.yml/badge.svg)](https://github.com/juju35/ha-dvf-france/actions/workflows/lint.yml)
[![Release](https://img.shields.io/github/v/release/juju35/ha-dvf-france)](https://github.com/juju35/ha-dvf-france/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/juju35/ha-dvf-france/blob/main/LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/julienstep9)
<!-- ha-marketplace:exclude-end -->

<p align="center"><img src="https://raw.githubusercontent.com/juju35/ha-dvf-france/main/custom_components/dvf_france/brand/icon.png" alt="Property Sales France" width="120"></p>

<p align="center">💛 <b>Free and open source.</b> Support my work with a coffee or a <a href="https://github.com/juju35/ha-dvf-france">star on GitHub ⭐</a><br>
<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="36"></a></p>

Property sales around a point in France, from the DVF open data: median price per m², number of sales, average surface and latest sale.

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-dvf-france&category=integration)

## Features

- **Houses and flats sold on their own**, over the last 5 full years and the current one
- **A true circle** around your point, not a whole town
- **Several areas**: one device per area
- Update every 24 hours; the source itself is published twice a year
- 22 languages, diagnostics without personal data

## Prerequisites

- Home Assistant 2025.8.0 or newer
- Outbound access to `apidf-preprod.cerema.fr` (Cerema, DVF+ open data)
- A point in France; Alsace, Moselle and Mayotte are not in the DVF data

<!-- ha-marketplace:exclude-start -->
## Installation

### Via the Marketplace (recommended)

Click the button below to add the repository directly:

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-dvf-france&category=integration)

Then click **Install** and restart Home Assistant.

Or manually:

1. Go to **Settings → Marketplace → Add from link**
2. Paste `https://github.com/juju35/ha-dvf-france`
3. Select **Integration** and click **Add**
4. Click **Install** and restart Home Assistant

### Manual

1. Download `dvf_france.zip` from the [latest release](https://github.com/juju35/ha-dvf-france/releases/latest)
2. Extract it into `/config/custom_components/dvf_france/`
3. Restart Home Assistant
<!-- ha-marketplace:exclude-end -->

## Configuration

Go to **Settings → Devices & services → Add integration** and search for **Property Sales France**.

Give the area a name, place the point on the map and set the radius (up to 700 m, 500 m by default). The point starts on the home set in Home Assistant. Add the integration again to watch another area.

### Sensors

| Sensor | Description |
|---|---|
| Median price per m² | Of every sale with a surface |
| Sales | Number of sales |
| Average surface | In m² |
| Latest sale price | With its `date` as an attribute |

## How it works

The integration asks for the sales of the square around your circle, then keeps those whose parcel is inside the circle. A sale without a built surface or a price is left out. The service answers for squares of 0.02° at most, hence the limit of the radius.

The square that holds your area is sent to the Cerema; the diagnostics hold neither the point nor the sales.

To debug:

```yaml
logger:
  default: warning
  logs:
    custom_components.dvf_france: debug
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

1. Bump `version` in `custom_components/dvf_france/manifest.json` and `VERSION` in `custom_components/dvf_france/const.py`
2. Add a `## <version> - <date>` section at the top of [CHANGELOG.md](https://github.com/juju35/ha-dvf-france/blob/main/CHANGELOG.md)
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

[MIT](https://github.com/juju35/ha-dvf-france/blob/main/LICENSE)

## Support

If you find this project useful, you can support its development:

<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50"></a>
