import pytest
from django.db.models import ProtectedError
from django.urls import reverse
from locations.models import Address, City, Country, Neighborhood, State

from institutions.models import Institution


@pytest.mark.django_db
def test_admin_creates_multiple_certificates_for_an_institution_and_profile(
    admin_client, admin_user, public_profile_factory
):
    public_profile_factory(user=admin_user).save()
    person = public_profile_factory(public_username="certificate-holder")
    person.user.save()
    person.save()
    country = Country.objects.create(name="Argentina")
    state = State.objects.create(name="Buenos Aires", country=country)
    city = City.objects.create(name="La Plata", state=state)
    neighborhood = Neighborhood.objects.create(name="Tolosa", city=city)
    address = Address.objects.create(
        street="Calle 50", number="123", neighborhood=neighborhood
    )
    institution = Institution.objects.create(
        name="Museum", description="A museum", image="institutions/museum.jpg",
        address=address,
    )
    url = reverse("admin:institutions_certificate_add")
    data = {"institution": institution.pk, "person": person.pk}

    for missing in data:
        response = admin_client.post(url, data | {missing: ""})
        assert response.status_code == 200
        assert response.context["adminform"].form.errors[missing] == [
            "This field is required."
        ]
        assert not institution.certificates.exists()
        assert not person.certificates.exists()

    for _ in range(2):
        response = admin_client.post(url, data)
        assert response.status_code == 302
        assert response.url == reverse("admin:institutions_certificate_changelist")

    certificates = list(institution.certificates.order_by("pk"))
    assert len(certificates) == 2
    assert [certificate.person for certificate in certificates] == [person, person]
    assert list(person.certificates.order_by("pk")) == certificates

    for parent in (institution, person):
        with pytest.raises(ProtectedError):
            parent.delete()
    assert institution.certificates.count() == person.certificates.count() == 2
