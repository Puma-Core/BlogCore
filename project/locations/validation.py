"""Validation of geographic names against the location catalog.

Only countries and states are validated against countries.dev. Cities and
neighborhoods are flexible: the catalog has no reliable records for them, so
the admin stores the entered name (trimmed and capitalized).
"""

from locations import catalog
from locations.catalog import CatalogPlace, CatalogUnavailable, PlaceNotFound
from locations.models import Country

__all__ = [
    "CatalogUnavailable",
    "LocationValidator",
    "PlaceNotFound",
]


class LocationValidator:
    """Resolve the canonical catalog spelling of countries and states.

    Each level is validated inside its parent scope: a state is checked within
    the selected country, so a same-named province in another country never
    satisfies the lookup.
    """

    def country_name(self, name: str) -> str:
        """Return the catalog spelling of a country name."""
        return catalog.find_country(name)["name"]

    def state_name(self, country: Country, name: str) -> str:
        """Return the catalog spelling of a state inside country."""
        return catalog.find_state(name, self._country(country))["name"]

    def _country(self, country: Country) -> CatalogPlace:
        return catalog.find_country(country.name)
