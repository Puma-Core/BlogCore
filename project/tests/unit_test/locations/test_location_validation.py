import pytest
from locations import catalog
from locations.models import City, Country, State
from locations.validation import CatalogUnavailable, LocationValidator, PlaceNotFound


@pytest.fixture
def validator():
    """Return the location validator under test."""
    return LocationValidator()


def test_validator_resolves_each_level_within_its_parent(validator, mocker):
    """Each level is validated inside the selected parent's catalog scope."""
    country = Country(name="Argentina")
    state = State(name="La Rioja Province", country=country)
    city = City(name="La Rioja", state=state)
    country_record = {"name": "Argentina", "alpha2Code": "AR"}
    state_record = {
        "name": "La Rioja Province",
        "countryCode": "AR",
        "admin1Code": "12",
    }
    find_country = mocker.patch.object(
        catalog, "find_country", return_value=country_record
    )
    find_state = mocker.patch.object(catalog, "find_state", return_value=state_record)
    find_place = mocker.patch.object(
        catalog,
        "find_populated_place",
        side_effect=[{"name": "La Rioja"}, {"name": "Patquía"}],
    )

    assert validator.country_name("argentina") == "Argentina"
    assert validator.state_name(country, "la rioja province") == "La Rioja Province"
    assert validator.city_name(state, "la rioja") == "La Rioja"
    assert validator.neighborhood_name(city, "patquia") == "Patquía"

    find_country.assert_any_call("Argentina")
    find_state.assert_any_call("la rioja province", country_record)
    find_state.assert_any_call("La Rioja Province", country_record)
    find_place.assert_any_call("la rioja", state_record, neighborhood=False)
    find_place.assert_any_call("patquia", state_record, neighborhood=True)


@pytest.mark.parametrize("error", [PlaceNotFound, CatalogUnavailable])
def test_validator_propagates_catalog_errors(validator, mocker, error):
    """Catalog failures reach the caller unchanged."""
    mocker.patch.object(catalog, "find_country", side_effect=error)

    with pytest.raises(error):
        validator.country_name("Argentina")
