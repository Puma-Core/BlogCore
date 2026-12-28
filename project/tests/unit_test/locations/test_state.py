import pytest
from django.db import IntegrityError, transaction
from locations.models import Country, State


def test_state_belongs_to_a_country():
    country = Country(id=1, name="Argentina")
    state = State(name="Buenos Aires", country=country)

    assert state.country_id == country.pk
    assert str(state) == "Buenos Aires"


@pytest.mark.django_db
def test_state_name_is_unique_within_its_country():
    argentina = Country.objects.create(name="Argentina")
    uruguay = Country.objects.create(name="Uruguay")

    State.objects.create(name="San José", country=argentina)
    State.objects.create(name="San José", country=uruguay)

    with pytest.raises(IntegrityError), transaction.atomic():
        State.objects.create(name="San José", country=argentina)
