import pytest
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from locations.models import Address, City, Country, Neighborhood, State


def test_address_requires_a_street():
    with pytest.raises(ValidationError) as exc:
        Address().clean_fields(exclude=["neighborhood"])

    assert set(exc.value.message_dict) == {"street"}


@pytest.mark.django_db
def test_address_stores_street_details_and_links_to_geographic_parents():
    country = Country.objects.create(name="Argentina")
    state = State.objects.create(name="Buenos Aires", country=country)
    city = City.objects.create(name="La Plata", state=state)
    neighborhood = Neighborhood.objects.create(name="Tolosa", city=city)
    house = Address.objects.create(street="Calle 2", neighborhood=neighborhood)
    unit = Address.objects.create(
        street="Calle 3", apartment="2B", floor="PB", neighborhood=neighborhood
    )

    house.refresh_from_db()
    unit.refresh_from_db()

    assert str(house) == "Calle 2"
    assert (house.apartment, house.floor) == ("", "")
    assert (unit.apartment, unit.floor) == ("2B", "PB")
    assert unit.neighborhood.city.state.country == country

    for place in (neighborhood, city, state, country):
        with pytest.raises(ProtectedError):
            place.delete()
