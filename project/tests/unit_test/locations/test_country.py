from locations.models import Country


def test_country_uses_its_name_as_its_label():
    country = Country(id=1, name="Argentina")

    assert country.pk == 1
    assert str(country) == "Argentina"
