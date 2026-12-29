import pytest
from django.db.models import ProtectedError
from locations.models import Address, City, Country, Neighborhood, State


def test_address_belongs_to_a_neighborhood():
    neighborhood = Neighborhood(id=1, name="Tolosa")
    address = Address(
        street="Calle 50",
        number="123",
        apartment="4",
        floor="2",
        neighborhood=neighborhood,
    )

    assert address.neighborhood_id == neighborhood.pk
    assert str(address) == "Calle 50 123"


@pytest.mark.django_db
def test_address_resolves_and_protects_its_geographic_parents():
    country = Country.objects.create(name="Argentina")
    state = State.objects.create(name="Buenos Aires", country=country)
    city = City.objects.create(name="La Plata", state=state)
    neighborhood = Neighborhood.objects.create(name="Tolosa", city=city)
    address = Address.objects.create(
        street="Calle 50", number="123", neighborhood=neighborhood
    )
    address.refresh_from_db()

    assert address.neighborhood == neighborhood
    assert address.neighborhood.city.state.country == country
    assert list(neighborhood.addresses.all()) == [address]

    with pytest.raises(ProtectedError):
        neighborhood.delete()
