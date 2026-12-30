import pytest
from django.urls import Resolver404, resolve
from rest_framework.test import APIRequestFactory

from institutions.models import Certificate
from posts.views import PublicProfileCertificateViewSet


list_view = PublicProfileCertificateViewSet.as_view({"get": "list"})


def create_certificate(person, institution, **overrides):
    defaults = {
        "person": person,
        "institution": institution,
        "title": "Analysis",
        "study_level": "Master",
        "link": "https://example.test/analysis",
        "description": "Formal coursework",
        "is_self_reported": False,
    }
    defaults.update(overrides)
    return Certificate.objects.create(**defaults)


@pytest.mark.django_db
def test_anonymous_get_lists_only_public_certificates_of_the_requested_profile(
    persisted_profile_factory, certificate_institution
) -> None:
    author = persisted_profile_factory("ada")
    other_author = persisted_profile_factory("grace")
    create_certificate(
        author,
        certificate_institution,
        title="Analysis",
        study_level="Master",
        link="https://example.test/analysis",
        description="Formal coursework",
    )
    create_certificate(author, certificate_institution, title="")
    create_certificate(other_author, certificate_institution, title="Topology")

    request = APIRequestFactory().get("/api/authors/ada/certificates/")
    response = list_view(request, public_username="ada")

    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"] == [
        {
            "title": "Analysis",
            "institution": "Example University",
            "institution_image": request.build_absolute_uri(certificate_institution.image.url),
            "is_self_reported": False,
            "link": "https://example.test/analysis",
            "description": "Formal coursework",
            "study_level": "Master",
        }
    ]


@pytest.mark.django_db
def test_anonymous_get_returns_certificates_ordered_by_pk(
    persisted_profile_factory, certificate_institution
) -> None:
    author = persisted_profile_factory("ada")
    create_certificate(author, certificate_institution, title="First")
    create_certificate(author, certificate_institution, title="Second")

    response = list_view(
        APIRequestFactory().get("/api/authors/ada/certificates/"),
        public_username="ada",
    )

    assert response.status_code == 200
    assert [item["title"] for item in response.data["results"]] == [
        "First",
        "Second",
    ]


@pytest.mark.django_db
def test_missing_profile_returns_not_found(
    persisted_profile_factory, certificate_institution
) -> None:
    author = persisted_profile_factory("ada")
    create_certificate(author, certificate_institution, title="Analysis")

    response = list_view(
        APIRequestFactory().get("/api/authors/missing/certificates/"),
        public_username="missing",
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_public_certificates_endpoint_rejects_writes_without_mutating_data(
    persisted_profile_factory, certificate_institution
) -> None:
    author = persisted_profile_factory("ada")
    create_certificate(author, certificate_institution, title="Analysis")
    certificate_count = Certificate.objects.count()

    response = list_view(
        APIRequestFactory().post("/api/authors/ada/certificates/", {"title": "New"}),
        public_username="ada",
    )

    assert response.status_code == 405
    assert Certificate.objects.count() == certificate_count


def test_public_certificates_route_resolves_with_trailing_slash() -> None:
    resolved = resolve("/api/authors/ada/certificates/")

    assert resolved.func.cls is PublicProfileCertificateViewSet
    assert resolved.kwargs == {"public_username": "ada"}


@pytest.mark.parametrize(
    "path",
    [
        "/api/authors/ada/certificates",
        "/api/authors/ada/certificates/1/",
    ],
)
def test_public_certificates_exposes_only_the_list_route(path: str) -> None:
    with pytest.raises(Resolver404):
        resolve(path)
