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
    data = {
        "institution": institution.pk,
        "person": person.pk,
        "title": "Conservation",
        "study_level": "B" * 32,
        "link": "http://example.test/conservation",
        "description": "Field work and habitat restoration.",
    }
    form = admin_client.get(url).context["adminform"].form
    assert set(form.fields) == set(data)

    for missing in ("institution", "person", "title", "link", "study_level"):
        response = admin_client.post(url, data | {missing: ""})
        assert response.status_code == 200
        assert response.context["adminform"].form.errors == {
            missing: ["This field is required."]
        }
        assert not institution.certificates.exists()
        assert not person.certificates.exists()

    response = admin_client.post(url, data | {"study_level": "B" * 33})
    assert response.status_code == 200
    assert response.context["adminform"].form.errors == {
        "study_level": ["Ensure this value has at most 32 characters (it has 33)."]
    }
    assert not institution.certificates.exists()
    assert not person.certificates.exists()

    for invalid_link in ("https://", "ftp://example.test/cert", "javascript:alert(1)"):
        response = admin_client.post(url, data | {"link": invalid_link})
        assert response.status_code == 200
        assert response.context["adminform"].form.errors == {
            "link": ["Enter a valid URL."]
        }
        assert not institution.certificates.exists()
        assert not person.certificates.exists()

    without_description = {key: value for key, value in data.items() if key != "description"}
    for certificate_data in (data, without_description):
        response = admin_client.post(url, certificate_data | {"is_self_reported": "on"})
        assert response.status_code == 302
        assert response.url == reverse("admin:institutions_certificate_changelist")

    certificates = list(institution.certificates.order_by("pk"))
    assert len(certificates) == 2
    assert [certificate.person for certificate in certificates] == [person, person]
    assert list(person.certificates.order_by("pk")) == certificates
    assert [(item.title, item.is_self_reported) for item in certificates] == [
        ("Conservation", False), ("Conservation", False),
    ]

    assert [(item.link, item.description) for item in certificates] == [
        (data["link"], data["description"]),
        (data["link"], ""),
    ]

    assert [item.study_level for item in certificates] == [data["study_level"]] * 2

    change_url = reverse("admin:institutions_certificate_change", args=[certificates[0].pk])
    response = admin_client.post(change_url, data | {"study_level": ""})
    assert response.status_code == 200
    assert response.context["adminform"].form.errors == {
        "study_level": ["This field is required."]
    }
    certificates[0].refresh_from_db()
    assert certificates[0].study_level == data["study_level"]
    assert institution.certificates.count() == person.certificates.count() == 2

    for parent in (institution, person):
        with pytest.raises(ProtectedError):
            parent.delete()
    assert institution.certificates.count() == person.certificates.count() == 2


@pytest.mark.django_db
def test_admin_can_correct_a_legacy_certificate_without_filling_missing_metadata(
    admin_client, admin_user, public_profile_factory, persisted_profile_factory,
    certificate_institution,
):
    public_profile_factory(user=admin_user).save()
    person = persisted_profile_factory("legacy-certificate-holder")
    certificate = person.certificates.create(
        institution=certificate_institution, title="Old title", is_self_reported=True,
    )
    url = reverse("admin:institutions_certificate_change", args=[certificate.pk])
    data = {
        "institution": certificate_institution.pk,
        "person": person.pk,
        "title": "Corrected title",
        "study_level": "",
        "link": "",
        "description": "",
    }

    response = admin_client.post(url, data)

    assert response.status_code == 302
    assert response.url == reverse("admin:institutions_certificate_changelist")
    certificate.refresh_from_db()
    assert certificate.title == data["title"]
    assert (certificate.link, certificate.description, certificate.study_level) == ("", "", "")
    assert certificate.person == person
    assert certificate.institution == certificate_institution
    assert certificate.is_self_reported is True
