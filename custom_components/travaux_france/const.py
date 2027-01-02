"""Constants of the Roadworks France integration."""

from typing import Final

DOMAIN: Final = "travaux_france"
VERSION: Final = "1.0.2"

EVENTS_URL: Final = (
    "https://tipi.bison-fute.gouv.fr/bison-fute-ouvert/publicationsDIR/Evenementiel-DIR/grt/RRN/content.xml"
)
ATTRIBUTION: Final = "Bison Futé, national roads open data"
MAX_BYTES: Final = 30 * 1024 * 1024
TIMEOUT: Final = 60
# Seconds the file is kept for the other areas: under the 30 minutes between two updates.
KEPT: Final = 25 * 60

# The names of DATEX II.
WORKS: Final = frozenset({"Roadworks", "ConstructionWorks", "MaintenanceWorks"})
CLOSED: Final = frozenset({"roadClosed", "carriagewayClosures"})

DEFAULT_RADIUS_M: Final = 20_000
MAX_RADIUS_M: Final = 100_000
