"""Constants for the Roadworks France integration."""

from typing import Final

DOMAIN: Final = "travaux_france"
VERSION: Final = "1.0.0"
CONF_LAT: Final = "latitude"
CONF_LON: Final = "longitude"
CONF_RADIUS_KM: Final = "radius_km"
DEFAULT_RADIUS_KM: Final = 20
UPDATE_INTERVAL_MINUTES: Final = 30
TRAVAUX_API_URL: Final = "https://tipi.bison-fute.gouv.fr/bison-fute-ouvert/api/v1/evenements"
