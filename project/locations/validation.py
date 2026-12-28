"""Validation of geographic names against the location catalog."""

from locations import catalog
from locations.catalog import CatalogPlace, CatalogUnavailable, PlaceNotFound
from locations.models import City, Country, State

__all__ = [
    "CatalogUnavailable",
    "LocationValidator",
    "PlaceNotFound",
]


class LocationValidator:
    """Resolve the canonical catalog spelling of each location level.

    Each level is validated inside its parent scope: states within the selected
    country, and cities and neighborhoods within the selected province, so the
    same name in another country never satisfies the lookup.
    """

    def country_name(self, name: str) -> str:
        """Return the catalog spelling of a country name."""
        return catalog.find_country(name)["name"]

    def state_name(self, country: Country, name: str) -> str:
        """Return the catalog spelling of a state inside country."""
        return catalog.find_state(name, self._country(country))["name"]

    def city_name(self, state: State, name: str) -> str:
        """Return the catalog spelling of a city inside state's province."""
        return catalog.find_populated_place(
            name, self._state(state), neighborhood=False
        )["name"]

    def neighborhood_name(self, city: City, name: str) -> str:
        """Return the catalog spelling of a neighborhood inside city's province."""
        return catalog.find_populated_place(
            name, self._state(city.state), neighborhood=True
        )["name"]

    def _country(self, country: Country) -> CatalogPlace:
        return catalog.find_country(country.name)

    def _state(self, state: State) -> CatalogPlace:
        return catalog.find_state(state.name, self._country(state.country))
