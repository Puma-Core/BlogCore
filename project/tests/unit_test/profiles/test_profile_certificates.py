import pytest
from django.urls import reverse

from institutions.models import Certificate


def profile_fields(username):
    return {
        "public_username": username,
        "first_name": "Test",
        "last_name": "User",
        "title": "Developer",
        "subtitle": "Building things",
        "specialty": "Software",
        "short_description": "A test profile.",
    }


@pytest.fixture
def owner_form(client, persisted_profile_factory, certificate_institution):
    owner = persisted_profile_factory("owner", is_staff=True)
    client.force_login(owner.user)
    url = reverse("admin:profiles_publicprofile_change", args=[owner.pk])
    data = profile_fields("owner") | {
        "certificates-TOTAL_FORMS": "1",
        "certificates-INITIAL_FORMS": "0",
        "certificates-0-institution": certificate_institution.pk,
        "certificates-0-title": "Software Engineering",
    }
    return owner, url, data


def certificate_formset(response):
    return next(
        inline.formset for inline in response.context["inline_admin_formsets"]
        if inline.formset.prefix == "certificates"
    )


def test_owner_can_add_a_self_reported_certificate_without_model_permission(
    client, owner_form, persisted_profile_factory, certificate_institution
):
    owner, url, data = owner_form
    other = persisted_profile_factory("other")
    assert not owner.user.has_perm("institutions.add_certificate")
    assert client.get(reverse("admin:institutions_certificate_add")).status_code == 403
    response = client.get(url)
    assert response.status_code == 200
    form = certificate_formset(response).empty_form
    assert {field.name for field in form.visible_fields()} == {"institution", "title"}
    assert not hasattr(form.fields["institution"].widget, "can_add_related")

    response = client.post(url, data | {
        "certificates-0-person": other.pk,
        "certificates-0-is_self_reported": "false",
    })
    assert response.status_code == 302
    assert response.url == reverse("admin:profiles_publicprofile_changelist")
    assert not other.certificates.exists()
    assert list(owner.certificates.values_list("institution_id", "title", "is_self_reported")) == [
        (certificate_institution.pk, "Software Engineering", True),
    ]
    client.logout()
    response = client.get(reverse("author-detail", args=[owner.public_username]))
    assert response.status_code == 200
    assert response.json()["certificates"] == [{
        "title": "Software Engineering",
        "institution": certificate_institution.name,
        "is_self_reported": True,
    }]


@pytest.mark.parametrize("missing", ["institution", "title"])
def test_inline_requires_institution_and_title(client, owner_form, missing):
    _, url, data = owner_form
    response = client.post(url, data | {f"certificates-0-{missing}": ""})
    assert response.status_code == 200
    assert certificate_formset(response).forms[0].errors == {
        missing: ["This field is required."]
    }
    assert not Certificate.objects.exists()


@pytest.mark.parametrize("record_owner", ["owner", "other"])
@pytest.mark.parametrize("initial_forms", ["0", "1"])
def test_inline_cannot_edit_or_delete_existing_records(
    client, owner_form, persisted_profile_factory, certificate_institution,
    record_owner, initial_forms,
):
    owner, url, data = owner_form
    person = owner if record_owner == "owner" else persisted_profile_factory("other")
    existing = Certificate.objects.create(
        person=person, institution=certificate_institution,
    )
    response = client.post(url, data | {
        "certificates-INITIAL_FORMS": initial_forms,
        "certificates-0-id": existing.pk,
        "certificates-0-DELETE": "on",
    })
    assert response.status_code == 200
    assert certificate_formset(response).non_form_errors() == [
        "Only new certificates can be added here."
    ]
    existing.refresh_from_db()
    assert (existing.person_id, existing.institution_id, existing.title, existing.is_self_reported) == (
        person.pk, certificate_institution.pk, "", False,
    )
    assert Certificate.objects.count() == 1


def test_staff_owner_cannot_post_certificates_to_another_profile(
    client, owner_form, persisted_profile_factory
):
    _, _, data = owner_form
    other = persisted_profile_factory("other")
    response = client.post(
        reverse("admin:profiles_publicprofile_change", args=[other.pk]), data,
    )
    assert response.status_code == 302
    assert response.url == reverse("admin:index")
    other.refresh_from_db()
    assert other.public_username == "other"
    assert not Certificate.objects.exists()


@pytest.mark.parametrize("is_staff,is_active", [(False, True), (True, False)])
def test_inactive_or_nonstaff_owner_cannot_post_certificates(
    client, owner_form, is_staff, is_active
):
    owner, url, data = owner_form
    owner.user.is_staff = is_staff
    owner.user.is_active = is_active
    owner.user.save(update_fields=["is_staff", "is_active"])
    response = client.post(url, data)
    assert response.status_code == 302
    assert response.url == f"{reverse('admin:login')}?next={url}"
    assert not Certificate.objects.exists()


def test_onboarding_still_creates_only_the_profile(
    client, db, user_factory, certificate_institution
):
    user = user_factory(username="new-staff", is_staff=True)
    user.save()
    client.force_login(user)
    url = reverse("admin:profiles_publicprofile_add")
    response = client.get(reverse("admin:institutions_certificate_add"))
    assert response.status_code == 302
    assert response.url == url
    response = client.get(url)
    assert response.status_code == 200
    assert all(
        inline.formset.prefix != "certificates"
        for inline in response.context["inline_admin_formsets"]
    )
    response = client.post(url, profile_fields("new-staff") | {
        "certificates-TOTAL_FORMS": "1",
        "certificates-INITIAL_FORMS": "0",
        "certificates-0-institution": certificate_institution.pk,
        "certificates-0-title": "Ignored during onboarding",
    })
    assert response.status_code == 302
    assert response.url == reverse("admin:profiles_publicprofile_changelist")
    assert user.public_profile.public_username == "new-staff"
    assert not Certificate.objects.exists()
