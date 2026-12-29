import pytest
from django.db.models import ImageField, ProtectedError
from institutions.models import Institution
from locations.models import Address, City, Country, Neighborhood, State


def test_institution_has_name_description_image_and_address():
    address = Address(id=1, street="Calle 50", number="123")
    institution = Institution(
        name="Museo", description="A local museum", image="institutions/museo.jpg",
        address=address,
    )

    assert institution.address_id == address.pk
    assert str(institution) == "Museo"
    assert isinstance(Institution._meta.get_field("image"), ImageField)
    assert {field.name for field in Institution._meta.fields} == {
        "id", "name", "description", "image", "address",
    }


@pytest.mark.django_db
def test_institution_resolves_address_and_protects_it():
    country = Country.objects.create(name="Argentina")
    state = State.objects.create(name="Buenos Aires", country=country)
    city = City.objects.create(name="La Plata", state=state)
    neighborhood = Neighborhood.objects.create(name="Tolosa", city=city)
    address = Address.objects.create(
        street="Calle 50", number="123", neighborhood=neighborhood
    )
    institution = Institution.objects.create(
        name="Museo", description="A local museum", image="institutions/museo.jpg",
        address=address,
    )
    institution.refresh_from_db()

    assert institution.address == address
    assert institution.address.neighborhood.city.state.country == country
    assert list(address.institutions.all()) == [institution]

    with pytest.raises(ProtectedError):
        address.delete()
