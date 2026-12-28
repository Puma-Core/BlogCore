"""Read-only client for the countries.dev location catalog.

This module only issues GET requests; it never writes to the remote service.
"""

import unicodedata
from typing import NotRequired, TypedDict, cast
from urllib.parse import quote

import requests
from django.conf import settings

TIMEOUT = 5


class PlaceNotFound(Exception):
    pass


class CatalogUnavailable(Exception):
    pass


class CatalogPlace(TypedDict):
    name: str
    asciiName: NotRequired[str]
    alpha2Code: NotRequired[str]
    countryCode: NotRequired[str]
    admin1Code: NotRequired[str]
    featureCode: NotRequired[str]


def _base_url() -> str:
    """Return the configured catalog base URL, or fail when it is unset."""
    base_url = getattr(settings, "LOCATION_CATALOG_BASE_URL", None)
    if not base_url:
        raise CatalogUnavailable
    return str(base_url).rstrip("/")


def _search(path: str, *, params: dict[str, str] | None = None) -> list[CatalogPlace]:
    """GET a catalog endpoint and return its validated place list.

    A 404 answer is a missing result and returns an empty list; transport,
    HTTP or payload problems raise CatalogUnavailable.
    """
    base_url = _base_url()
    try:
        response = requests.get(f"{base_url}{path}", params=params, timeout=TIMEOUT)
        if response.status_code == 404:
            return []
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        raise CatalogUnavailable from error

    if not isinstance(data, list) or any(
        not isinstance(place, dict)
        or not isinstance(place.get("name"), str)
        or not place["name"].strip()
        for place in data
    ):
        raise CatalogUnavailable
    return cast("list[CatalogPlace]", data)


def _name_key(name: str) -> str:
    """Return a name normalized for case- and whitespace-insensitive comparison."""
    return " ".join(unicodedata.normalize("NFC", name).split()).casefold()


def _without_accents(name: str) -> str:
    """Strip combining accent marks so lookups accept unaccented input."""
    return "".join(
        char
        for char in unicodedata.normalize("NFD", name)
        if not unicodedata.combining(char)
    )


def find_country(name: str) -> CatalogPlace:
    """Return the catalog country matching name, or raise PlaceNotFound."""
    query = _without_accents(name)
    key = _name_key(query)
    for place in _search(f"/name/{quote(query, safe='')}"):
        if key == _name_key(_without_accents(place["name"])):
            return place
    raise PlaceNotFound


def _find_places(
    name: str, country_code: str, feature_class: str
) -> list[CatalogPlace]:
    """Search places of one feature class in a country, keeping name matches only."""
    key = _name_key(name)
    return [
        place
        for place in _search(
            "/places",
            params={
                "q": name,
                "country": country_code,
                "class": feature_class,
                "limit": "100",
            },
        )
        if place.get("countryCode") == country_code
        and key in (_name_key(place["name"]), _name_key(place.get("asciiName") or ""))
    ]


def find_state(name: str, country: CatalogPlace) -> CatalogPlace:
    """Return the ADM1 state of country matching name, or raise PlaceNotFound."""
    country_code = country.get("alpha2Code")
    if not country_code:
        raise CatalogUnavailable
    for place in _find_places(name, country_code, "A"):
        if place.get("featureCode") == "ADM1":
            return place
    raise PlaceNotFound


def find_populated_place(
    name: str, state: CatalogPlace, *, neighborhood: bool
) -> CatalogPlace:
    """Return the city or neighborhood of state matching name, or raise PlaceNotFound.

    Cities are PPL* records other than PPLX; neighborhoods are PPLX only.
    """
    code = state.get("admin1Code")
    country = state.get("countryCode")
    if not code or not country:
        raise CatalogUnavailable
    for place in _find_places(name, country, "P"):
        if place.get("admin1Code") != code:
            continue
        feature = place.get("featureCode") or ""
        is_neighborhood = feature == "PPLX"
        if feature.startswith("PPL") and is_neighborhood == neighborhood:
            return place
    raise PlaceNotFound
