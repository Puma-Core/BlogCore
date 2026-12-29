import re

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils.html import escape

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
        "certificates-0-study_level": "S" * 32,
        "certificates-0-link": "https://example.test/engineering",
        "certificates-0-description": "Coursework\n<strong>Not HTML</strong>",
    }
    return owner, url, data


def certificate_formset(response):
    return next(
        inline.formset for inline in response.context["inline_admin_formsets"]
        if inline.formset.prefix == "certificates"
    )


@pytest.mark.parametrize("include_description", [True, False])
def test_owner_can_add_a_self_reported_certificate_without_model_permission(
    client, owner_form, persisted_profile_factory, certificate_institution,
    include_description,
):
    owner, url, data = owner_form
    if not include_description:
        data.pop("certificates-0-description")
    description = data.get("certificates-0-description", "")
    other = persisted_profile_factory("other")
    assert not owner.user.has_perm("institutions.add_certificate")
    assert client.get(reverse("admin:institutions_certificate_add")).status_code == 403
    response = client.get(url)
    assert response.status_code == 200
    form = certificate_formset(response).empty_form
    assert {field.name for field in form.visible_fields()} == {
        "institution", "title", "study_level", "link", "description",
    }
    assert not hasattr(form.fields["institution"].widget, "can_add_related")

    response = client.post(url, data | {
        "certificates-0-person": other.pk,
        "certificates-0-is_self_reported": "false",
    })
    assert response.status_code == 302
    assert response.url == reverse("admin:profiles_publicprofile_changelist")
    assert not other.certificates.exists()
    assert list(owner.certificates.values_list(
        "institution_id", "title", "is_self_reported", "link", "description", "study_level",
    )) == [(
        certificate_institution.pk, "Software Engineering", True,
        data["certificates-0-link"], description, data["certificates-0-study_level"],
    )]
    client.logout()
    response = client.get(reverse("author-detail", args=[owner.public_username]))
    assert response.status_code == 200
    assert response.json()["certificates"] == [{
        "title": "Software Engineering",
        "institution": certificate_institution.name,
        "is_self_reported": True,
        "link": data["certificates-0-link"],
        "description": description,
        "study_level": data["certificates-0-study_level"],
    }]


def test_owner_can_reopen_edit_and_add_certificates_in_one_inline(
    client, owner_form, persisted_profile_factory, certificate_institution,
):
    owner, url, data = owner_form
    issuer = owner.certificates.create(
        institution=certificate_institution, link="javascript:alert(1)",
        description="Legacy issuer record <strong>not HTML</strong>",
    )
    other = persisted_profile_factory("other")
    foreign = other.certificates.create(
        institution=certificate_institution, is_self_reported=True,
        title="Somebody else's certificate", description="Other owner's details",
    )
    title = 'Software Engineering <em>& "Security"</em>'
    response = client.post(url, data | {"certificates-0-title": title})
    assert response.status_code == 302
    assert response.url == reverse("admin:profiles_publicprofile_changelist")
    existing = owner.certificates.get(is_self_reported=True)

    response = client.get(url)
    assert response.status_code == 200
    html = response.content.decode()
    formset = certificate_formset(response)
    assert [form.instance.pk for form in formset.initial_forms] == [existing.pk]
    assert len(formset.extra_forms) == 1
    section = re.search(r'<section id="issuer-certificates"[^>]*>(.*?)</section>', html, re.S)
    assert section is not None
    assert html.index('id="certificate-section"') < html.index('id="certificates-group"') < section.start()
    for value in (
        "Untitled certificate", certificate_institution.name, "Institution-issued certificates",
        issuer.description, issuer.link,
    ):
        assert str(escape(value)) in section[1]
    assert not re.search(r"<(?:input|select|textarea|button|a)\b", section[1])
    assert str(escape(title)) in html
    assert title not in html
    assert "<strong>Not HTML</strong>" not in html
    assert str(escape(foreign.title)) not in html
    assert str(escape(foreign.description)) not in html
    assert '<input type="hidden" name="certificates-INITIAL_FORMS" value="1"' in html
    assert 'id="id_certificates-0-title"' in html
    assert 'id="id_certificates-0-DELETE"' in html
    assert 'id="id_certificates-1-title"' in html
    assert 'id="id_certificates-1-DELETE"' not in html
    assert 'id="id_certificates-__prefix__-title"' in html
    assert 'id="id_certificates-__prefix__-DELETE"' not in html
    assert not owner.user.has_perm("institutions.change_certificate")
    assert client.get(reverse("admin:institutions_certificate_change", args=[issuer.pk])).status_code == 403

    issuer_snapshot = Certificate.objects.values().get(pk=issuer.pk)
    foreign_snapshot = Certificate.objects.values().get(pk=foreign.pk)
    next_title = "Another saved certificate"
    updated = "Updated title"
    extra = {
        name.replace("certificates-0-", "certificates-1-"): value
        for name, value in data.items() if name.startswith("certificates-0-")
    }
    response = client.post(url, data | extra | {
        "certificates-TOTAL_FORMS": "2", "certificates-INITIAL_FORMS": "1",
        "certificates-0-id": existing.pk, "certificates-0-title": updated,
        "certificates-0-person": other.pk, "certificates-0-is_self_reported": "false",
        "certificates-1-title": next_title, "_continue": "1",
    })
    assert response.status_code == 302
    assert response.url == url
    response = client.get(response.url)
    assert response.status_code == 200
    assert [form.instance.title for form in certificate_formset(response).initial_forms] == [
        updated, next_title,
    ]
    assert list(owner.certificates.order_by("pk").values_list("title", "is_self_reported")) == [
        (issuer.title, False), (updated, True), (next_title, True),
    ]
    existing.refresh_from_db()
    assert (existing.person_id, existing.title, existing.is_self_reported) == (owner.pk, updated, True)
    assert Certificate.objects.values().get(pk=issuer.pk) == issuer_snapshot
    assert Certificate.objects.values().get(pk=foreign.pk) == foreign_snapshot


def test_owner_can_save_an_edit_with_a_blank_extra_certificate_row(client, owner_form):
    owner, url, data = owner_form
    existing = owner.certificates.create(
        institution_id=data["certificates-0-institution"],
        title="Before",
        study_level=data["certificates-0-study_level"],
        link=data["certificates-0-link"],
        is_self_reported=True,
    )

    response = client.post(url, data | {
        "certificates-TOTAL_FORMS": "2",
        "certificates-INITIAL_FORMS": "1",
        "certificates-0-id": existing.pk,
        "certificates-0-title": "After",
        "certificates-1-institution": "",
        "certificates-1-title": "",
        "certificates-1-study_level": "",
        "certificates-1-link": "",
        "certificates-1-description": "",
        "_save": "1",
    })

    assert response.status_code == 302
    assert response.url == reverse("admin:profiles_publicprofile_changelist")
    assert list(owner.certificates.values_list("pk", "title", "is_self_reported")) == [
        (existing.pk, "After", True),
    ]


def test_owner_can_delete_a_saved_certificate_only_on_successful_save(
    client, owner_form, certificate_institution,
):
    owner, url, data = owner_form
    existing = owner.certificates.create(
        institution=certificate_institution, title="Remove this certificate",
        link=data["certificates-0-link"], study_level=data["certificates-0-study_level"],
        is_self_reported=True,
    )
    issuer = owner.certificates.create(
        institution=certificate_institution, title="Keep this issuer certificate",
    )
    public_url = reverse("author-detail", args=[owner.public_username])
    assert not owner.user.has_perm("institutions.delete_certificate")
    response = client.get(url)
    assert response.status_code == 200
    assert b'id="id_certificates-0-DELETE"' in response.content
    delete = data | {
        "certificates-INITIAL_FORMS": "1", "certificates-0-id": existing.pk,
        "certificates-0-DELETE": "on", "certificates-0-title": "", "_save": "1",
    }
    response = client.post(url, delete | {"certificates-TOTAL_FORMS": "2", "certificates-1-title": "Incomplete"})
    assert response.status_code == 200
    assert certificate_formset(response).forms[1].errors == {
        "institution": ["This field is required."], "study_level": ["This field is required."],
        "link": ["This field is required."],
    }
    assert set(owner.certificates.values_list("pk", flat=True)) == {existing.pk, issuer.pk}
    response = client.get(public_url)
    assert response.status_code == 200
    assert [item["title"] for item in response.json()["certificates"]] == [existing.title, issuer.title]

    response = client.post(url, delete)
    assert response.status_code == 302
    assert response.url == reverse("admin:profiles_publicprofile_changelist")
    assert list(owner.certificates.values_list("pk", flat=True)) == [issuer.pk]
    client.logout()
    response = client.get(public_url)
    assert response.status_code == 200
    assert response.json()["certificates"] == [{
        "title": issuer.title, "institution": certificate_institution.name,
        "is_self_reported": False, "link": "", "description": "", "study_level": "",
    }]


def test_inline_preserves_missing_metadata_when_editing_a_legacy_certificate(
    client, owner_form, certificate_institution,
):
    owner, url, data = owner_form
    existing = owner.certificates.create(
        institution=certificate_institution, title="Legacy title", is_self_reported=True,
    )
    response = client.post(url, data | {
        "certificates-INITIAL_FORMS": "1", "certificates-0-id": existing.pk,
        "certificates-0-link": "", "certificates-0-study_level": "",
    })
    assert response.status_code == 302
    assert response.url == reverse("admin:profiles_publicprofile_changelist")
    existing.refresh_from_db()
    assert (existing.title, existing.link, existing.study_level, existing.is_self_reported) == (
        data["certificates-0-title"], "", "", True,
    )


@pytest.mark.parametrize("missing", ["institution", "title", "link", "study_level"])
def test_submitted_inline_requires_certificate_fields(client, owner_form, missing):
    _, url, data = owner_form
    response = client.post(url, data | {f"certificates-0-{missing}": ""})
    assert response.status_code == 200
    assert certificate_formset(response).forms[0].errors == {
        missing: ["This field is required."]
    }
    assert not Certificate.objects.exists()


def test_inline_rejects_33_character_study_level(client, owner_form):
    _, url, data = owner_form
    response = client.post(url, data | {"certificates-0-study_level": "S" * 33})
    assert response.status_code == 200
    assert certificate_formset(response).forms[0].errors == {
        "study_level": ["Ensure this value has at most 32 characters (it has 33)."]
    }
    assert not Certificate.objects.exists()


def assert_study_level_suggestions(page_client, url, input_ids, levels):
    with CaptureQueriesContext(connection) as queries:
        response = page_client.get(url)
    assert response.status_code == 200
    assert sum(
        'SELECT DISTINCT' in query["sql"] and '"institutions_certificate"."study_level"' in query["sql"]
        for query in queries
    ) == 1
    html = response.content.decode()
    inputs = re.findall(r'<input\b[^>]*\blist="certificate-study-levels"[^>]*>', html)
    assert len(inputs) == len(input_ids)
    assert re.findall(r'\bid="([^"]+)"', " ".join(inputs)) == input_ids
    assert all('type="text"' in control and 'maxlength="32"' in control for control in inputs)
    lists = re.findall(r'<datalist id="certificate-study-levels">(.*?)</datalist>', html, re.S)
    assert len(lists) == 1
    assert re.findall(r'<option value="([^"]*)"></option>', lists[0]) == [
        str(escape(level)) for level in levels
    ]


def test_admin_forms_share_escaped_study_level_suggestions(
    client, owner_form, admin_client, admin_user, public_profile_factory, certificate_institution,
):
    owner, inline_url, data = owner_form
    public_profile_factory(user=admin_user).save()
    add_url = reverse("admin:institutions_certificate_add")
    standalone_level = "Undergraduate"
    inline_level = '<script>"Level"&</script>'
    for _ in range(2):
        response = admin_client.post(add_url, {
            "institution": certificate_institution.pk,
            "person": owner.pk,
            "title": "Public issuer certificate",
            "link": "https://example.test/issuer",
            "study_level": standalone_level,
        })
        assert response.status_code == 302

    assert list(owner.certificates.order_by("pk").values_list("study_level", flat=True)) == [
        standalone_level, standalone_level,
    ]
    Certificate.objects.create(
        person=owner, institution=certificate_institution, title="", study_level="Hidden level",
    )
    Certificate.objects.create(
        person=owner, institution=certificate_institution, title="Legacy certificate",
    )
    assert_study_level_suggestions(
        client, inline_url, ["id_certificates-0-study_level", "id_certificates-__prefix__-study_level"],
        [standalone_level],
    )

    response = client.post(inline_url, data | {"certificates-0-study_level": inline_level})
    assert response.status_code == 302
    assert owner.certificates.get(is_self_reported=True).study_level == inline_level
    assert_study_level_suggestions(
        client, inline_url,
        ["id_certificates-0-study_level", "id_certificates-1-study_level", "id_certificates-__prefix__-study_level"],
        [inline_level, standalone_level],
    )
    assert_study_level_suggestions(
        admin_client, add_url, ["id_study_level"], [inline_level, standalone_level],
    )


@pytest.mark.parametrize("link", ["https://", "ftp://example.test/cert", "javascript:alert(1)"])
def test_inline_rejects_invalid_or_non_web_urls(client, owner_form, link):
    _, url, data = owner_form
    response = client.post(url, data | {"certificates-0-link": link})
    assert response.status_code == 200
    assert certificate_formset(response).forms[0].errors == {
        "link": ["Enter a valid URL."]
    }
    assert not Certificate.objects.exists()


@pytest.mark.parametrize("record_owner, self_reported", [("owner", False), ("other", True), ("other", False)])
@pytest.mark.parametrize("delete", [False, True])
@pytest.mark.parametrize("initial_forms", ["0", "1"])
def test_out_of_scope_row_prevents_saving_any_inline_changes(
    client, owner_form, persisted_profile_factory, certificate_institution,
    record_owner, self_reported, delete, initial_forms,
):
    owner, url, data = owner_form
    person = owner if record_owner == "owner" else persisted_profile_factory("other")
    existing = person.certificates.create(
        institution=certificate_institution, title="Out of scope", is_self_reported=self_reported,
    )
    if initial_forms == "1":
        owner.certificates.create(institution=certificate_institution, title="Own row", is_self_reported=True)
    before = list(Certificate.objects.order_by("pk").values())
    response = client.post(url, data | {
        "certificates-TOTAL_FORMS": "2", "certificates-INITIAL_FORMS": initial_forms,
        "certificates-0-id": existing.pk, "certificates-0-DELETE": "on" if delete else "",
        "certificates-1-title": "Valid new row", "certificates-1-institution": certificate_institution.pk,
        "certificates-1-study_level": "Degree", "certificates-1-link": "https://example.test/new",
    })
    assert response.status_code == 200
    assert certificate_formset(response).non_form_errors() == [
        "The submitted certificate rows do not match this profile's editable certificates."
    ]
    assert list(Certificate.objects.order_by("pk").values()) == before


@pytest.mark.parametrize("mismatch", [
    "duplicate", "multiple-ids-for-one-row", "new-with-id", "new-with-delete",
    "missing-id", "invalid-id", "truncated", "id-outside-row-count",
])
def test_mismatched_rows_prevent_saving_any_inline_changes(
    client, owner_form, certificate_institution, mismatch,
):
    owner, url, data = owner_form
    first, second = [
        owner.certificates.create(institution=certificate_institution, title=title, is_self_reported=True)
        for title in ("First", "Second")
    ]
    before = list(Certificate.objects.order_by("pk").values())
    changes = {
        "certificates-TOTAL_FORMS": "3", "certificates-INITIAL_FORMS": "2",
        "certificates-0-id": first.pk, "certificates-1-id": second.pk,
        "certificates-1-DELETE": "on",
    }
    changes.update({
        "duplicate": {"certificates-1-id": first.pk},
        "multiple-ids-for-one-row": {"certificates-1-id": [first.pk, second.pk]},
        "new-with-id": {"certificates-2-id": second.pk},
        "id-outside-row-count": {"certificates-3-id": first.pk},
        "new-with-delete": {"certificates-2-DELETE": "on"},
        "missing-id": {"certificates-1-id": ""},
        "invalid-id": {"certificates-1-id": "not a certificate ID"},
        "truncated": {"certificates-TOTAL_FORMS": "1"},
    }[mismatch])
    response = client.post(url, data | changes)
    assert response.status_code == 200
    assert certificate_formset(response).non_form_errors() == [
        "The submitted certificate rows do not match this profile's editable certificates."
    ]
    assert list(Certificate.objects.order_by("pk").values()) == before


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
    assert b'id="certificate-section"' not in response.content
    assert b'id="issuer-certificates"' not in response.content
    assert b'id="certificates-group"' not in response.content
    response = client.post(url, profile_fields("new-staff") | {
        "certificates-TOTAL_FORMS": "1",
        "certificates-INITIAL_FORMS": "0",
        "certificates-0-institution": certificate_institution.pk,
        "certificates-0-title": "Ignored during onboarding",
        "certificates-0-link": "https://example.test/onboarding",
        "certificates-0-study_level": "Ignored level",
        "certificates-0-description": "Ignored metadata",
    })
    assert response.status_code == 302
    assert response.url == reverse("admin:profiles_publicprofile_changelist")
    assert user.public_profile.public_username == "new-staff"
    assert not Certificate.objects.exists()
