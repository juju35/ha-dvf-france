"""Constants for the Property Sales France (DVF) integration."""

from typing import Final

DOMAIN: Final = "dvf_france"
VERSION: Final = "1.0.0"
CONF_COMMUNE: Final = "commune_code"
CONF_RADIUS_M: Final = "radius_m"
DEFAULT_RADIUS_M: Final = 500
UPDATE_INTERVAL_HOURS: Final = 12
DVF_API_URL: Final = "https://api.cquest.org/dvf"
