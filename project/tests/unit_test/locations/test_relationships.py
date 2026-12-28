import pytest
from django.db import IntegrityError
from locations.models import City, Country, Neighborhood, State


@pytest.mark.django_db
def test_location_relationships_keep_the_same_ids_after_renaming():
    country = Country.objects.create(name="Original country")
    state = State.objects.create(name="Original state", country_id=country.pk)
    city = City.objects.create(name="Original city", state_id=state.pk)
    neighborhood = Neighborhood.objects.create(name="Neighborhood", city_id=city.pk)

    for place, new_name in (
        (country, "Renamed country"),
        (state, "Renamed state"),
        (city, "Renamed city"),
    ):
        place.name = new_name
        place.save(update_fields=["name"])

    saved = Neighborhood.objects.select_related("city__state__country").get(
        pk=neighborhood.pk
    )

    assert saved.city_id == city.pk
    assert saved.city.state_id == state.pk
    assert saved.city.state.country_id == country.pk
    assert saved.city.name == "Renamed city"
    assert saved.city.state.name == "Renamed state"
    assert saved.city.state.country.name == "Renamed country"


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize(
    ("model", "parent_id_field"),
    [
        (State, "country_id"),
        (City, "state_id"),
        (Neighborhood, "city_id"),
    ],
)
def test_database_rejects_location_with_nonexistent_parent_id(model, parent_id_field):
    with pytest.raises(IntegrityError):
        model.objects.create(name="Orphan location", **{parent_id_field: 999_999})

    assert not model.objects.filter(name="Orphan location").exists()
