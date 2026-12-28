import pytest
from locations import catalog
from locations.models import Country
from locations.validation import CatalogUnavailable, LocationValidator, PlaceNotFound


@pytest.fixture
def validator():
    """Return the location validator under test."""
    return LocationValidator()


def test_validator_resolves_country_and_state_within_its_parent(validator, mocker):
    """Country and state names are validated inside the selected country's scope."""
    country = Country(name="Argentina")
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

    assert validator.country_name("argentina") == "Argentina"
    assert validator.state_name(country, "la rioja province") == "La Rioja Province"

    find_country.assert_any_call("Argentina")
    find_state.assert_any_call("la rioja province", country_record)


@pytest.mark.parametrize("error", [PlaceNotFound, CatalogUnavailable])
def test_validator_propagates_catalog_errors(validator, mocker, error):
    """Catalog failures reach the caller unchanged."""
    mocker.patch.object(catalog, "find_country", side_effect=error)

    with pytest.raises(error):
        validator.country_name("Argentina")


def test_state_validation_requires_country_code_from_catalog(validator, mocker):
    """A country record without alpha2Code cannot scope a state lookup."""
    country = Country(name="Argentina")
    mocker.patch.object(catalog, "find_country", return_value={"name": "Argentina"})

    with pytest.raises(CatalogUnavailable):
        validator.state_name(country, "Santa Fe Province")
