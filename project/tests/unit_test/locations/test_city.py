from locations.models import City, State


def test_city_belongs_to_a_state():
    state = State(id=1, name="Buenos Aires")
    city = City(name="La Plata", state=state)

    assert city.state_id == state.pk
    assert str(city) == "La Plata"
