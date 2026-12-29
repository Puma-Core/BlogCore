import pytest
from django.db.models import ProtectedError
from django.urls import reverse


@pytest.mark.django_db
def test_admin_creates_multiple_certificates_for_an_institution_and_profile(
    admin_client, admin_user, public_profile_factory, persisted_profile_factory,
    certificate_institution,
):
    public_profile_factory(user=admin_user).save()
    person = persisted_profile_factory("certificate-holder")
    institution = certificate_institution
    url = reverse("admin:institutions_certificate_add")
    data = {"institution": institution.pk, "person": person.pk, "title": "Conservation"}
    form = admin_client.get(url).context["adminform"].form
    assert "is_self_reported" not in form.fields

    for missing in data:
        response = admin_client.post(url, data | {missing: ""})
        assert response.status_code == 200
        assert response.context["adminform"].form.errors[missing] == [
            "This field is required."
        ]
        assert not institution.certificates.exists()
        assert not person.certificates.exists()

    for _ in range(2):
        response = admin_client.post(url, data | {"is_self_reported": "on"})
        assert response.status_code == 302
        assert response.url == reverse("admin:institutions_certificate_changelist")

    certificates = list(institution.certificates.order_by("pk"))
    assert len(certificates) == 2
    assert [certificate.person for certificate in certificates] == [person, person]
    assert list(person.certificates.order_by("pk")) == certificates
    assert [(item.title, item.is_self_reported) for item in certificates] == [
        ("Conservation", False), ("Conservation", False),
    ]

    for parent in (institution, person):
        with pytest.raises(ProtectedError):
            parent.delete()
    assert institution.certificates.count() == person.certificates.count() == 2
