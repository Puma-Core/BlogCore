from locations.models import City, Neighborhood


def test_neighborhood_belongs_to_a_city():
    city = City(id=1, name="La Plata")
    neighborhood = Neighborhood(name="Tolosa", city=city)

    assert neighborhood.city_id == city.pk
    assert str(neighborhood) == "Tolosa"
