import pytest
from django.db.models import ProtectedError
from locations.models import City, Country, Neighborhood, State


def test_neighborhood_belongs_to_a_city():
    city = City(id=1, name="La Plata")
    neighborhood = Neighborhood(name="Tolosa", city=city)

    assert neighborhood.city_id == city.pk
    assert str(neighborhood) == "Tolosa"


@pytest.mark.django_db
def test_neighborhood_resolves_and_protects_its_geographic_parents():
    country = Country.objects.create(name="Argentina")
    state = State.objects.create(name="Buenos Aires", country=country)
    city = City.objects.create(name="La Plata", state=state)
    neighborhood = Neighborhood.objects.create(name="Tolosa", city=city)
    neighborhood.refresh_from_db()

    assert neighborhood.city.state.country == country

    for place in (city, state, country):
        with pytest.raises(ProtectedError):
            place.delete()
