import pytest
from django.db import IntegrityError, transaction
from locations.models import City, Country, State


def test_city_belongs_to_a_state():
    state = State(id=1, name="Buenos Aires")
    city = City(name="La Plata", state=state)

    assert city.state_id == state.pk
    assert str(city) == "La Plata"


@pytest.mark.django_db
def test_city_name_is_unique_within_its_state():
    country = Country.objects.create(name="Argentina")
    buenos_aires = State.objects.create(name="Buenos Aires", country=country)
    mendoza = State.objects.create(name="Mendoza", country=country)

    City.objects.create(name="San Martín", state=buenos_aires)
    City.objects.create(name="San Martín", state=mendoza)

    with pytest.raises(IntegrityError), transaction.atomic():
        City.objects.create(name="San Martín", state=buenos_aires)
