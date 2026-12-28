from locations.models import Country, State


def test_state_belongs_to_a_country():
    country = Country(id=1, name="Argentina")
    state = State(name="Buenos Aires", country=country)

    assert state.country_id == country.pk
    assert str(state) == "Buenos Aires"
