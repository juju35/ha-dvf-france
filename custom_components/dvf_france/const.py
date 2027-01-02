"""Constants of the Property Sales France integration."""

from typing import Final

DOMAIN: Final = "dvf_france"
VERSION: Final = "1.0.2"

API_URL: Final = "https://apidf-preprod.cerema.fr/dvf_opendata/geomutations/"
ATTRIBUTION: Final = "DVF+ open data, DGFiP and Cerema"
# Houses and flats sold on their own, in the nomenclature of DVF+.
HOMES: Final = "111,121"
YEARS: Final = 5
MAX_PAGES: Final = 10
MAX_BYTES: Final = 20 * 1024 * 1024
TIMEOUT: Final = 60

DEFAULT_RADIUS_M: Final = 500
# The service answers for a square of 0.02 degree at most.
MAX_RADIUS_M: Final = 700
# Half of that square, less the rounding: in the far north of France, 700 m of longitude are a little more.
MAX_HALF_BOX: Final = 0.00999
