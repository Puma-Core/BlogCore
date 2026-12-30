import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor


@pytest.mark.django_db(transaction=True)
def test_existing_certificate_survives_title_and_provenance_migration(
    persisted_profile_factory, certificate_institution
):
    previous = [("institutions", "0002_certificate")]
    target = [("institutions", "0003_certificate_title_and_provenance")]
    profile = persisted_profile_factory("legacy-holder")
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    try:
        executor.migrate(previous)
        old_apps = executor.loader.project_state(previous).apps
        legacy = old_apps.get_model("institutions", "Certificate").objects.create(
            person_id=profile.pk, institution_id=certificate_institution.pk,
        )

        new_apps = MigrationExecutor(connection).migrate(target).apps
        certificates = new_apps.get_model("institutions", "Certificate").objects
        assert list(certificates.values_list(
            "pk", "person_id", "institution_id", "title", "is_self_reported",
        )) == [(legacy.pk, profile.pk, certificate_institution.pk, "", False)]
    finally:
        MigrationExecutor(connection).migrate(latest)


@pytest.mark.django_db(transaction=True)
def test_titled_certificates_survive_link_and_description_migration(
    persisted_profile_factory, certificate_institution
):
    previous = [("institutions", "0003_certificate_title_and_provenance")]
    target = [("institutions", "0004_certificate_link_and_description")]
    profile = persisted_profile_factory("metadata-legacy-holder")
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    try:
        executor.migrate(previous)
        old_apps = executor.loader.project_state(previous).apps
        certificates = old_apps.get_model("institutions", "Certificate").objects
        records = [certificates.create(
            person_id=profile.pk, institution_id=certificate_institution.pk,
            title=title, is_self_reported=self_reported,
        ) for title, self_reported in (("Botany", True), ("Wildlife Survey", False))]

        new_apps = MigrationExecutor(connection).migrate(target).apps
        certificates = new_apps.get_model("institutions", "Certificate").objects
        assert list(certificates.order_by("pk").values_list(
            "pk", "person_id", "institution_id", "title", "is_self_reported",
            "link", "description",
        )) == [
            (
                record.pk, profile.pk, certificate_institution.pk,
                record.title, record.is_self_reported, "", "",
            )
            for record in records
        ]
    finally:
        MigrationExecutor(connection).migrate(latest)


@pytest.mark.django_db(transaction=True)
def test_existing_certificate_survives_study_level_migration(
    persisted_profile_factory, certificate_institution
):
    previous = [("institutions", "0004_certificate_link_and_description")]
    target = [("institutions", "0005_certificate_study_level")]
    profile = persisted_profile_factory("study-level-legacy-holder")
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    try:
        executor.migrate(previous)
        old_apps = executor.loader.project_state(previous).apps
        legacy = old_apps.get_model("institutions", "Certificate").objects.create(
            person_id=profile.pk, institution_id=certificate_institution.pk,
            title="Ecology", link="https://example.test/ecology", description="Fieldwork",
            is_self_reported=True,
        )

        new_apps = MigrationExecutor(connection).migrate(target).apps
        certificates = new_apps.get_model("institutions", "Certificate").objects
        assert list(certificates.values_list(
            "pk", "person_id", "institution_id", "title", "link", "description",
            "is_self_reported", "study_level",
        )) == [(
            legacy.pk, profile.pk, certificate_institution.pk, "Ecology",
            "https://example.test/ecology", "Fieldwork", True, "",
        )]
    finally:
        MigrationExecutor(connection).migrate(latest)
